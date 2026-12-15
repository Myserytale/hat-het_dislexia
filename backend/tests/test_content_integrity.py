"""
Teste de integritate a conținutului (lecții + simulare) și a legăturilor dintre ele.

Un conținut inconsistent (ex: o recomandare către o lecție inexistentă, un quiz cu
răspunsul corect în afara opțiunilor) ar strica experiența elevului, deci îl validăm automat.
"""
import re

import pytest

from conftest import EXAM_ID

HEX_COLOR = re.compile(r"^#[0-9A-Fa-f]{6}$")
# Lecțiile sunt gândite pe "bucăți mici" (chunking) pentru elevii cu dislexie
MAX_CHUNK_CHARS = 600


@pytest.fixture(scope="module")
def lessons(client):
    summaries = client.get("/api/lessons").json()
    return [client.get(f"/api/lessons/{s['id']}").json() for s in summaries]


@pytest.fixture(scope="module")
def exam(client):
    return client.get(f"/api/exams/{EXAM_ID}").json()


# --------------------------------------------------------------------------- #
# Listare & filtrare
# --------------------------------------------------------------------------- #
def test_lessons_are_sorted_by_order(client):
    orders = [lesson["order"] for lesson in client.get("/api/lessons").json()]
    assert orders == sorted(orders)


def test_lesson_ids_are_unique(client):
    ids = [lesson["id"] for lesson in client.get("/api/lessons").json()]
    assert len(ids) == len(set(ids))


@pytest.mark.parametrize("category", ["Morfologie", "Fonetică", "Literatură", "Redactare"])
def test_filter_lessons_by_category(client, category):
    res = client.get("/api/lessons", params={"category": category})
    assert res.status_code == 200
    data = res.json()
    assert data, f"categoria {category} nu are lecții"
    assert all(lesson["category"] == category for lesson in data)


def test_filter_with_unknown_category_returns_empty_list(client):
    res = client.get("/api/lessons", params={"category": "Matematică"})
    assert res.status_code == 200
    assert res.json() == []


def test_category_filter_is_case_sensitive(client):
    """Documentează comportamentul actual: filtrarea nu ignoră majusculele."""
    assert client.get("/api/lessons", params={"category": "morfologie"}).json() == []


def test_unknown_lesson_returns_404(client):
    res = client.get("/api/lessons/lectie-inexistenta")
    assert res.status_code == 404
    assert "nu a fost găsită" in res.json()["detail"]


def test_lesson_list_items_expose_required_fields(client):
    for item in client.get("/api/lessons").json():
        for field in ("id", "title", "category", "difficulty", "order", "summary"):
            assert item[field] not in (None, ""), f"{item['id']}: câmpul {field} lipsește"
        assert "chunks" not in item  # lista rămâne ușoară


# --------------------------------------------------------------------------- #
# Chunking, audio, quiz
# --------------------------------------------------------------------------- #
def test_every_lesson_has_at_least_two_chunks(lessons):
    for lesson in lessons:
        assert len(lesson["chunks"]) >= 2, lesson["id"]


def test_chunk_indexes_are_sequential_starting_from_one(lessons):
    for lesson in lessons:
        assert [c["chunk_index"] for c in lesson["chunks"]] == list(range(1, len(lesson["chunks"]) + 1)), lesson["id"]


def test_chunks_are_short_enough_for_dyslexic_readers(lessons):
    for lesson in lessons:
        for chunk in lesson["chunks"]:
            assert 0 < len(chunk["content"]) <= MAX_CHUNK_CHARS, f"{lesson['id']} chunk {chunk['chunk_index']}"


def test_every_chunk_has_title_content_and_audio_text(lessons):
    for lesson in lessons:
        for chunk in lesson["chunks"]:
            assert chunk["title"].strip()
            assert chunk["content"].strip()
            assert chunk["audio_text"].strip(), f"{lesson['id']}#{chunk['chunk_index']} fără text audio (TTS)"


def test_audio_text_has_no_visual_only_symbols(lessons):
    """Textul citit de TTS nu trebuie să conțină săgeți / bulinele care ar fi pronunțate ciudat."""
    for lesson in lessons:
        for chunk in lesson["chunks"]:
            assert not re.search(r"[➡→•]", chunk["audio_text"]), f"{lesson['id']}#{chunk['chunk_index']}"


def test_quick_quiz_is_well_formed(lessons):
    for lesson in lessons:
        for chunk in lesson["chunks"]:
            quiz = chunk.get("quick_quiz")
            if not quiz:
                continue
            where = f"{lesson['id']}#{chunk['chunk_index']}"
            assert len(quiz["options"]) >= 2, where
            assert len(set(quiz["options"])) == len(quiz["options"]), f"{where}: opțiuni duplicate"
            assert 0 <= quiz["correct_index"] < len(quiz["options"]), where
            assert quiz["hint"].strip() and quiz["explanation"].strip(), where


def test_every_lesson_has_audio_summary(lessons):
    for lesson in lessons:
        assert (lesson["audio_summary"] or "").strip(), lesson["id"]


# --------------------------------------------------------------------------- #
# Scheme vizuale (mind-maps)
# --------------------------------------------------------------------------- #
def test_visual_scheme_edges_reference_existing_nodes(lessons):
    for lesson in lessons:
        scheme = lesson["visual_scheme"]
        assert scheme, lesson["id"]
        node_ids = {n["id"] for n in scheme["nodes"]}
        assert len(node_ids) == len(scheme["nodes"]), f"{lesson['id']}: id-uri de noduri duplicate"
        for edge in scheme["edges"]:
            assert edge["from_node"] in node_ids, lesson["id"]
            assert edge["to_node"] in node_ids, lesson["id"]


def test_visual_scheme_nodes_use_valid_hex_colors(lessons):
    for lesson in lessons:
        for node in lesson["visual_scheme"]["nodes"]:
            assert HEX_COLOR.match(node["color"]), f"{lesson['id']}/{node['id']}: {node['color']}"


def test_visual_scheme_has_no_orphan_nodes(lessons):
    for lesson in lessons:
        scheme = lesson["visual_scheme"]
        connected = {e["from_node"] for e in scheme["edges"]} | {e["to_node"] for e in scheme["edges"]}
        assert {n["id"] for n in scheme["nodes"]} <= connected, lesson["id"]


# --------------------------------------------------------------------------- #
# Simulare: coerență internă + legătura cu lecțiile
# --------------------------------------------------------------------------- #
def test_every_exam_question_links_to_an_existing_lesson(client, exam):
    for q in exam["questions"]:
        res = client.get(f"/api/lessons/{q['related_lesson_id']}")
        assert res.status_code == 200, f"{q['id']} -> lecție inexistentă {q['related_lesson_id']}"


def test_exam_question_ids_are_unique_and_ordered(exam):
    ids = [q["id"] for q in exam["questions"]]
    assert len(ids) == len(set(ids))
    orders = [q["order"] for q in exam["questions"]]
    assert orders == sorted(orders)


def test_multiple_choice_options_are_unique_and_lettered_in_order(exam):
    letters = ["A.", "B.", "C.", "D."]
    for q in exam["questions"]:
        if q["type"] == "multiple_choice":
            assert 3 <= len(q["options"]) <= 4, q["id"]
            assert len(set(q["options"])) == len(q["options"]), q["id"]
            assert [o[:2] for o in q["options"]] == letters[: len(q["options"])], q["id"]


def test_exam_question_types_and_points_are_valid(exam):
    for q in exam["questions"]:
        assert q["type"] in {"multiple_choice", "essay", "short_answer"}
        assert q["points"] > 0
        assert q["prompt"].strip()


def test_correct_answer_of_every_mc_question_is_one_of_its_options():
    """Verificare directă în baza de date (în API răspunsurile sunt ascunse)."""
    from app.core.database import SessionLocal
    from app.models.entities import ExamModel

    db = SessionLocal()
    try:
        stored = db.query(ExamModel).filter(ExamModel.id == EXAM_ID).first()
        for q in stored.questions:
            if q["type"] == "multiple_choice":
                assert q["correct_answer"] in q["options"], q["id"]
    finally:
        db.close()


def test_exam_questions_have_audio_prompt_or_prompt_for_tts(exam):
    """Fiecare cerință trebuie să poată fi citită audio (adaptare CES)."""
    for q in exam["questions"]:
        assert (q.get("audio_prompt") or q["prompt"]).strip(), q["id"]


def test_total_exam_points_plus_ex_officio_do_not_exceed_100(exam):
    assert sum(q["points"] for q in exam["questions"]) + 10 <= 100



# --------------------------------------------------------------------------- #
# Toate simulările (issue #7): barem MEC 90p + 10p oficiu, legături valide
# --------------------------------------------------------------------------- #
ALL_EXAM_IDS = ["simulare-en-romana-model-1", "simulare-en-romana-model-2", "simulare-en-romana-model-3"]


def _stored_exam(exam_id):
    from app.core.database import SessionLocal
    from app.models.entities import ExamModel

    with SessionLocal() as db:
        return db.get(ExamModel, exam_id).questions


def test_curriculum_has_8_to_10_lessons_and_3_simulations(client):
    assert 8 <= len(client.get("/api/lessons").json()) <= 10
    assert {e["id"] for e in client.get("/api/exams").json()} >= set(ALL_EXAM_IDS)


@pytest.mark.parametrize("exam_id", ALL_EXAM_IDS)
def test_every_simulation_sums_to_90_points_per_mec_structure(exam_id):
    questions = _stored_exam(exam_id)
    by_section = {}
    for q in questions:
        by_section[q["section"]] = by_section.get(q["section"], 0) + q["points"]
    assert by_section == {"Subiectul I - A": 30, "Subiectul I - B": 30, "Subiectul II": 30}
    assert sum(by_section.values()) + 10 == 100


@pytest.mark.parametrize("exam_id", ALL_EXAM_IDS)
def test_every_simulation_question_is_well_formed(client, exam_id):
    lesson_ids = {lesson["id"] for lesson in client.get("/api/lessons").json()}
    questions = _stored_exam(exam_id)
    assert [q["order"] for q in questions] == sorted(q["order"] for q in questions)
    assert len({q["id"] for q in questions}) == len(questions)
    for q in questions:
        assert q["related_lesson_id"] in lesson_ids, f"{exam_id}/{q['id']}"
        assert q["correct_answer"], f"{exam_id}/{q['id']}"
        if q["type"] == "multiple_choice":
            assert q["correct_answer"] in q["options"], f"{exam_id}/{q['id']}"
            assert [o[:2] for o in q["options"]] == ["A.", "B.", "C.", "D."][: len(q["options"])]
        if q["type"] == "essay":
            assert q["essay_keywords"], f"{exam_id}/{q['id']} fără cuvinte-cheie pentru barem"


@pytest.mark.parametrize("exam_id", ["simulare-en-romana-model-2", "simulare-en-romana-model-3"])
def test_new_simulations_include_short_answer_items_and_reach_100(submit, exam_id):
    questions = _stored_exam(exam_id)
    assert any(q["type"] == "short_answer" for q in questions)
    from conftest import make_essay

    answers = {q["id"]: (make_essay(160) if q["type"] == "essay" else q["correct_answer"]) for q in questions}
    essay = next(q for q in questions if q["type"] == "essay")
    # compunerea trebuie să atingă toate grupurile de cuvinte-cheie ale temei
    answers[essay["id"]] += " " + " ".join(group[0] for group in essay["essay_keywords"])
    body = submit(answers, exam_id=exam_id).json()
    assert body["mistakes"] == [] and body["total_score"] == 100.0
