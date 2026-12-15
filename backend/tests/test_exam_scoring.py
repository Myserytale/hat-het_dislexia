"""
Teste pentru logica de notare a simulării (ExamService) conform baremului.

Acoperă: punctele din oficiu, notarea alegerilor multiple, pragurile compunerii
(Subiectul II: 150 / 80 / 10 cuvinte), pragul de promovare, mesajele de feedback,
persistența rezultatelor și gestionarea erorilor.
"""
import pytest

from conftest import CORRECT_MC_ANSWERS, EXAM_ID, make_essay

EX_OFFICIO = 10.0
MC_POINTS = 6.0
ESSAY_POINTS = 20.0


# --------------------------------------------------------------------------- #
# Puncte din oficiu & cazuri extreme
# --------------------------------------------------------------------------- #
def test_empty_submission_gets_only_ex_officio_points(submit):
    res = submit({})
    assert res.status_code == 200
    body = res.json()
    assert body["total_score"] == EX_OFFICIO
    assert body["passed"] is False
    # Toate cele 8 întrebări sunt greșite / necompletate
    assert body["mistakes_count"] == 8
    assert all(m["user_answer"] == "(Necompletat)" for m in body["mistakes"])


def test_score_is_never_below_ex_officio_or_above_max(submit, perfect_answers):
    low = submit({"q1": "Z"}).json()["total_score"]
    high = submit(perfect_answers).json()["total_score"]
    assert 10.0 <= low <= 100.0
    assert 10.0 <= high <= 100.0


def test_perfect_submission_has_no_mistakes(submit, perfect_answers):
    body = submit(perfect_answers).json()
    assert body["mistakes_count"] == 0
    assert body["mistakes"] == []
    assert body["passed"] is True


def test_perfect_submission_score_matches_rubric_sum(submit, perfect_answers):
    """7 x 6p (alegere multiplă) + 20p (compunere) + 10p oficiu = 72p cu baremul curent."""
    body = submit(perfect_answers).json()
    assert body["total_score"] == 7 * MC_POINTS + ESSAY_POINTS + EX_OFFICIO


def test_perfect_submission_recommends_a_lesson_anyway(submit, perfect_answers):
    """Fără greșeli, elevul primește totuși o recomandare de aprofundare."""
    body = submit(perfect_answers).json()
    assert len(body["recommendations"]) == 1
    assert "Felicitări" in body["recommendations"][0]["reason"]


# --------------------------------------------------------------------------- #
# Alegere multiplă
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("qid", sorted(CORRECT_MC_ANSWERS))
def test_each_single_wrong_mc_answer_costs_exactly_six_points(submit, perfect_answers, qid):
    perfect = submit(perfect_answers).json()["total_score"]
    answers = dict(perfect_answers)
    answers[qid] = "D. răspuns greșit" if not CORRECT_MC_ANSWERS[qid].startswith("D") else "A. greșit"
    body = submit(answers).json()
    assert body["total_score"] == perfect - MC_POINTS
    assert body["mistakes_count"] == 1
    assert body["mistakes"][0]["question_id"] == qid
    assert body["mistakes"][0]["points_lost"] == MC_POINTS


def test_mc_answer_with_only_the_letter_is_accepted(submit, perfect_answers):
    answers = dict(perfect_answers)
    answers["q1"] = "B"
    assert submit(answers).json()["mistakes_count"] == 0


def test_mc_answer_is_trimmed_of_whitespace(submit, perfect_answers):
    answers = dict(perfect_answers)
    answers["q3"] = "   B. Epitet   "
    assert submit(answers).json()["mistakes_count"] == 0


def test_mc_blank_answer_is_marked_as_unanswered(submit, perfect_answers):
    answers = dict(perfect_answers)
    answers["q2"] = "   "
    body = submit(answers).json()
    assert body["mistakes_count"] == 1
    assert body["mistakes"][0]["user_answer"] == "(Necompletat)"


def test_mc_mistake_contains_correct_answer_and_explanation(submit, perfect_answers):
    answers = dict(perfect_answers)
    answers["q3"] = "A. Metaforă"
    mistake = submit(answers).json()["mistakes"][0]
    assert mistake["correct_answer"] == "B. Epitet"
    assert mistake["rubric_explanation"]
    assert mistake["encouraging_tip"].startswith("Nu te descuraja")
    assert mistake["related_lesson_id"] == "figuri-de-stil-metafora"


def test_extra_unknown_question_ids_are_rejected(submit, perfect_answers):
    answers = dict(perfect_answers)
    answers["q999"] = "A. ceva"
    res = submit(answers)
    assert res.status_code == 400
    assert "q999" in res.json()["detail"]


# --------------------------------------------------------------------------- #
# Subiectul II - compunerea (barem: lungime 40%, structură 25%, varietate 20%, temă 15%)
# --------------------------------------------------------------------------- #
def _essay_result(submit, words):
    answers = dict(CORRECT_MC_ANSWERS)
    answers["q8"] = make_essay(words)
    return submit(answers).json()


@pytest.mark.parametrize(
    "words, expected_essay_points",
    [
        (0, 0.0),        # necompletat
        (10, 0.0),       # limita: <= 10 cuvinte => 0p
        (11, 7.0),       # un singur paragraf scurt: lungime 20%, fără structură
        (79, 13.5),      # ultima valoare sub pragul de 80 (lungime 20%)
        (80, 17.5),      # prag parțial: lungime 70%, restul baremului îndeplinit
        (149, 17.5),     # ultima valoare sub 150
        (150, 20.0),     # prag complet
        (400, 20.0),     # mult peste prag
    ],
)
def test_essay_word_count_thresholds(submit, words, expected_essay_points):
    body = _essay_result(submit, words)
    expected_total = EX_OFFICIO + 7 * MC_POINTS + expected_essay_points
    assert body["total_score"] == expected_total


def test_essay_under_150_words_generates_mistake_with_points_lost(submit):
    body = _essay_result(submit, 100)
    assert body["mistakes_count"] == 1
    mistake = body["mistakes"][0]
    assert mistake["question_id"] == "q8"
    assert mistake["points_lost"] == pytest.approx(2.5)  # 20 - 17.5
    assert "100 cuvinte" in mistake["user_answer"]
    assert "sub limita de 150" in mistake["rubric_explanation"]


def test_essay_with_150_words_generates_no_mistake(submit):
    assert _essay_result(submit, 150)["mistakes_count"] == 0


def test_blank_essay_is_unanswered_and_points_to_composition_lesson(submit):
    body = _essay_result(submit, 0)
    mistake = body["mistakes"][0]
    assert mistake["user_answer"] == "(Necompletat)"
    assert mistake["points_lost"] == ESSAY_POINTS
    assert "textul-narativ-compunere" in [r["lesson_id"] for r in body["recommendations"]]


def test_long_short_essay_text_is_truncated_in_mistake_report(submit):
    answers = dict(CORRECT_MC_ANSWERS)
    answers["q8"] = "a" * 500  # un singur "cuvânt" foarte lung
    mistake = submit(answers).json()["mistakes"][0]
    assert mistake["user_answer"].endswith("...")
    assert len(mistake["user_answer"]) <= 53


def test_essay_word_count_ignores_extra_whitespace_and_newlines(submit):
    answers = dict(CORRECT_MC_ANSWERS)
    answers["q8"] = make_essay(150).replace(" ", "   ") + "   \n"
    assert submit(answers).json()["mistakes_count"] == 0


def test_repetitive_filler_essay_does_not_get_full_marks(submit):
    """Regresie: 150+ cuvinte din aceeași propoziție repetată primeau 100% din punctaj."""
    from conftest import make_repetitive_essay

    answers = dict(CORRECT_MC_ANSWERS)
    answers["q8"] = make_repetitive_essay(300)
    body = submit(answers).json()
    mistake = next(m for m in body["mistakes"] if m["question_id"] == "q8")
    assert mistake["points_lost"] >= ESSAY_POINTS / 2
    assert "repetă" in mistake["rubric_explanation"]
    assert "Introducere" in mistake["rubric_explanation"]


def test_off_topic_essay_loses_topic_points(submit):
    off_topic = make_essay(150)
    for word in ("pădurea", "câinele", "Animalul", "fagilor", "puiului"):
        off_topic = off_topic.replace(word, "orașul")
    off_topic = off_topic.replace("Azor", "Ion")
    answers = {**CORRECT_MC_ANSWERS, "q8": off_topic}
    mistake = next(m for m in submit(answers).json()["mistakes"] if m["question_id"] == "q8")
    assert "tema" in mistake["rubric_explanation"]
    assert 0 < mistake["points_lost"] < ESSAY_POINTS / 2


# --------------------------------------------------------------------------- #
# Prag de promovare & feedback
# --------------------------------------------------------------------------- #
def test_passed_flag_is_true_at_or_above_50_points(submit):
    # 10 oficiu + 6*4 (mc) + 20 (eseu) = 54 => promovat
    answers = {k: v for k, v in list(CORRECT_MC_ANSWERS.items())[:4]}
    answers["q8"] = make_essay(150)
    body = submit(answers).json()
    assert body["total_score"] == 54.0
    assert body["passed"] is True


def test_passed_flag_is_false_below_50_points(submit):
    # 10 oficiu + 6*3 (mc) + 20 (eseu) = 48 => nepromovat
    answers = {k: v for k, v in list(CORRECT_MC_ANSWERS.items())[:3]}
    answers["q8"] = make_essay(150)
    body = submit(answers).json()
    assert body["total_score"] == 48.0
    assert body["passed"] is False


def test_passed_flag_boundary_exactly_50_points(submit):
    # 10 + 6*4 (24) + 14 (eseu parțial) = 48 ; 10 + 6*5 (30) + 4 (eseu scurt) = 44
    # nu există combinație exactă de 50p; verificăm monotonia în jurul pragului
    below = submit({"q1": CORRECT_MC_ANSWERS["q1"], "q2": CORRECT_MC_ANSWERS["q2"],
                    "q3": CORRECT_MC_ANSWERS["q3"], "q8": make_essay(150)}).json()
    above = submit({"q1": CORRECT_MC_ANSWERS["q1"], "q2": CORRECT_MC_ANSWERS["q2"],
                    "q3": CORRECT_MC_ANSWERS["q3"], "q4": CORRECT_MC_ANSWERS["q4"],
                    "q8": make_essay(150)}).json()
    assert below["passed"] is False and above["passed"] is True
    assert above["total_score"] > below["total_score"]


@pytest.mark.parametrize(
    "answers_builder, expected_prefix",
    [
        (lambda: {}, "Important este că ai terminat"),                      # < 50
        (lambda: {**dict(list(CORRECT_MC_ANSWERS.items())[:4]),
                  "q8": make_essay(150)}, "Bun efort"),                      # 54 => [50, 70)
        (lambda: {**CORRECT_MC_ANSWERS, "q8": make_essay(150)}, "Foarte bine"),  # 72 => [70, 85)
    ],
)
def test_feedback_message_matches_score_band(submit, answers_builder, expected_prefix):
    body = submit(answers_builder()).json()
    assert body["feedback_message"].startswith(expected_prefix)


# --------------------------------------------------------------------------- #
# Recomandări
# --------------------------------------------------------------------------- #
def test_recommendations_are_unique_per_lesson(submit):
    # q4 și q6 trimit ambele la aceeași lecție de fonetică
    answers = {k: v for k, v in CORRECT_MC_ANSWERS.items() if k not in ("q4", "q6")}
    answers["q8"] = make_essay(150)
    body = submit(answers).json()
    lesson_ids = [r["lesson_id"] for r in body["recommendations"]]
    assert lesson_ids == ["fonetica-diftong-triftong-hiat"]
    assert body["mistakes_count"] == 2


def test_recommendations_reference_existing_lessons(client, submit):
    body = submit({}).json()
    assert body["recommendations"], "O simulare goală trebuie să genereze recomandări"
    for rec in body["recommendations"]:
        assert client.get(f"/api/lessons/{rec['lesson_id']}").status_code == 200
        assert rec["title"] and rec["category"] and rec["reason"]


# --------------------------------------------------------------------------- #
# Erori & persistență
# --------------------------------------------------------------------------- #
def test_submit_unknown_exam_returns_400(submit):
    res = submit({}, exam_id="examen-inexistent")
    assert res.status_code == 400
    assert "nu a fost găsit" in res.json()["detail"]


def test_submit_without_answers_field_returns_422(client):
    res = client.post("/api/exams/submit", json={"exam_id": EXAM_ID})
    assert res.status_code == 422


def test_submit_with_non_string_answers_returns_422(client):
    res = client.post(
        "/api/exams/submit",
        json={"exam_id": EXAM_ID, "answers": {"q1": ["B"]}},
    )
    assert res.status_code == 422


def test_submit_without_body_returns_422(client):
    assert client.post("/api/exams/submit").status_code == 422


def test_student_name_defaults_to_elev(client):
    res = client.post("/api/exams/submit", json={"exam_id": EXAM_ID, "answers": {}})
    assert res.status_code == 200
    assert res.json()["student_name"] == "Elev"


def test_student_name_with_diacritics_and_symbols_is_preserved(submit):
    name = "Ștefan-Ioan Țărănoiu <3 'quote' \"dq\""
    assert submit({}, student_name=name).json()["student_name"] == name


def test_result_is_persisted_and_retrievable(client, submit, perfect_answers):
    created = submit(perfect_answers).json()
    fetched = client.get(f"/api/exams/results/{created['result_id']}")
    assert fetched.status_code == 200
    saved = fetched.json()
    assert saved["total_score"] == created["total_score"]
    assert saved["exam_id"] == created["exam_id"]
    assert saved["student_name"] == created["student_name"]
    assert saved["mistakes_count"] == created["mistakes_count"]
    assert saved["passed"] == created["passed"]


def test_saved_result_with_mistakes_roundtrips(client, submit):
    created = submit({}).json()
    saved = client.get(f"/api/exams/results/{created['result_id']}").json()
    assert saved["mistakes_count"] == created["mistakes_count"] == 8
    assert [m["question_id"] for m in saved["mistakes"]] == [m["question_id"] for m in created["mistakes"]]
    assert saved["recommendations"] == created["recommendations"]


def test_unknown_result_id_returns_404(client):
    res = client.get("/api/exams/results/nu-exista")
    assert res.status_code == 404


def test_result_ids_are_unique_across_submissions(submit):
    ids = {submit({}).json()["result_id"] for _ in range(25)}
    assert len(ids) == 25


def test_submission_is_deterministic(submit, perfect_answers):
    a = submit(perfect_answers).json()
    b = submit(perfect_answers).json()
    for key in ("total_score", "passed", "mistakes_count", "feedback_message"):
        assert a[key] == b[key]
