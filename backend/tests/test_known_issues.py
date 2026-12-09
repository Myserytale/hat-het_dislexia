"""
DEFECTE CUNOSCUTE (Known Issues) descoperite de QA.

Fiecare test descrie comportamentul CORECT AȘTEPTAT și este marcat `xfail` pentru că
aplicația actuală nu îl respectă încă. Astfel:
  * suita rămâne verde în CI (codul colegilor nu este modificat de QA),
  * defectele sunt documentate executabil și reproductibile,
  * când un coleg remediază defectul, testul devine XPASS (raportat în `pytest -rX`)
    și markerul `xfail` poate fi șters.

Rulare doar a acestor teste:   pytest tests/test_known_issues.py -rxX
"""
import pytest

from conftest import CORRECT_MC_ANSWERS, EXAM_ID, make_essay

known_issue = pytest.mark.xfail(strict=False)


# --------------------------------------------------------------------------- #
# BUG-001 (Major) - Scorul maxim nu poate atinge 100 de puncte
# --------------------------------------------------------------------------- #
@known_issue
def test_BUG_001_perfect_submission_reaches_max_score(submit):
    """Răspunsuri perfecte ar trebui să dea max_score (100), dar baremul însumează doar 72p
    (7 x 6p + 20p + 10p oficiu). Pragul de feedback 'Excelent' (>= 85) este de neatins."""
    answers = {**CORRECT_MC_ANSWERS, "q8": make_essay(150)}
    body = submit(answers).json()
    assert body["total_score"] == body["max_score"]


@known_issue
def test_BUG_001b_exam_questions_sum_to_90_points(client):
    exam = client.get(f"/api/exams/{EXAM_ID}").json()
    assert sum(q["points"] for q in exam["questions"]) == 90


# --------------------------------------------------------------------------- #
# BUG-002 (Major) - Corectare MC prea permisivă (compară doar prima literă)
# --------------------------------------------------------------------------- #
@known_issue
def test_BUG_002_mc_answer_with_correct_letter_but_wrong_text_is_not_accepted(submit):
    """'B. Un băiat din sat' (textul opțiunii C) nu ar trebui să primească punctaj pentru q1 (B)."""
    answers = {**CORRECT_MC_ANSWERS, "q8": make_essay(150), "q1": "B. text complet greșit"}
    assert submit(answers).json()["mistakes_count"] == 1


@known_issue
def test_BUG_002b_mc_answer_with_arbitrary_text_starting_with_letter_is_not_accepted(submit):
    answers = {**CORRECT_MC_ANSWERS, "q8": make_essay(150), "q3": "Bla bla bla"}  # începe cu "B"
    assert submit(answers).json()["mistakes_count"] == 1


# --------------------------------------------------------------------------- #
# BUG-003 (Minor/UX) - Preferințele nu sunt validate (domenii, valori permise)
# --------------------------------------------------------------------------- #
@known_issue
@pytest.mark.parametrize("size", [-5, 0, 3, 500])
def test_BUG_003_font_size_must_be_in_a_sane_range(client, reset_preferences, size):
    from conftest import DEFAULT_PREFERENCES

    res = client.put("/api/preferences", json={**DEFAULT_PREFERENCES, "font_size": size})
    assert res.status_code == 422


@known_issue
def test_BUG_003b_color_theme_must_be_a_known_theme(client, reset_preferences):
    from conftest import DEFAULT_PREFERENCES

    res = client.put("/api/preferences", json={**DEFAULT_PREFERENCES, "color_theme": "tema-inexistenta"})
    assert res.status_code == 422


@known_issue
@pytest.mark.parametrize("speed", [-1.0, 0.0, 50.0])
def test_BUG_003c_tts_speed_must_be_in_a_sane_range(client, reset_preferences, speed):
    from conftest import DEFAULT_PREFERENCES

    res = client.put("/api/preferences", json={**DEFAULT_PREFERENCES, "tts_speed": speed})
    assert res.status_code == 422


@known_issue
@pytest.mark.parametrize("minutes", [-30, 61, 600])
def test_BUG_003d_extra_time_is_limited_to_ministry_maximum_of_60_minutes(client, reset_preferences, minutes):
    """Metodologia CES permite timp suplimentar de cel mult 60 de minute."""
    from conftest import DEFAULT_PREFERENCES

    res = client.put("/api/preferences", json={**DEFAULT_PREFERENCES, "extra_time_minutes": minutes})
    assert res.status_code == 422


# --------------------------------------------------------------------------- #
# BUG-004 (Major/Security) - Protecția anti-fraudă a asistentului AI se ocolește fără diacritice
# --------------------------------------------------------------------------- #
@known_issue
@pytest.mark.parametrize(
    "message",
    [
        "da-mi raspunsul direct",
        "Fa-mi tema",
        "Rezolva exercitiul 4",
        "Dă-mi  răspunsul",            # spațiu dublu
        "Dă-mi rãspunsul",             # variantă Unicode (ã)
    ],
)
def test_BUG_004_guardrail_works_without_diacritics_and_with_spacing_variants(client, message):
    data = client.post("/api/ai/chat", json={"message": message}).json()
    assert "nu să îți dau răspunsul direct" in data["reply"]


# --------------------------------------------------------------------------- #
# BUG-005 (Minor) - Detectarea temelor ignoră scrierea fără diacritice
# --------------------------------------------------------------------------- #
@known_issue
@pytest.mark.parametrize(
    "message, expected",
    [
        ("Ce este o silaba?", "DIFTONG"),
        ("Explica-mi naratiunea", "INTRODUCERE"),
        ("Ce este o figura de stil?", "EPITET"),
    ],
)
def test_BUG_005_topic_detection_works_without_diacritics(client, message, expected):
    reply = client.post("/api/ai/chat", json={"message": message}).json()["reply"]
    assert expected in reply


# --------------------------------------------------------------------------- #
# BUG-006 (Minor) - Potriviri false prin subșir ("caz" în "ocazie", "cazan")
# --------------------------------------------------------------------------- #
@known_issue
@pytest.mark.parametrize("message", ["Ce înseamnă cuvântul ocazie?", "Am văzut un cazan mare"])
def test_BUG_006_case_keyword_does_not_match_inside_other_words(client, message):
    reply = client.post("/api/ai/chat", json={"message": message}).json()["reply"]
    assert "Nominativ" not in reply


# --------------------------------------------------------------------------- #
# BUG-007 (Minor) - Cuvintele evidențiate nu apar în textul fragmentului
# --------------------------------------------------------------------------- #
@known_issue
def test_BUG_007_highlight_keywords_appear_in_chunk_content(client):
    """Un cuvânt-cheie absent din text nu poate fi evidențiat (ex: 'despărțire' în lecția de fonetică)."""
    missing = []
    for summary in client.get("/api/lessons").json():
        lesson = client.get(f"/api/lessons/{summary['id']}").json()
        for chunk in lesson["chunks"]:
            text = chunk["content"].lower()
            missing += [
                f"{lesson['id']}#{chunk['chunk_index']}:{kw}"
                for kw in chunk["highlight_keywords"]
                if kw.lower() not in text
            ]
    assert missing == []


# --------------------------------------------------------------------------- #
# BUG-008 (Minor/Robustețe) - Date de intrare fără limite de lungime
# --------------------------------------------------------------------------- #
@known_issue
def test_BUG_008_student_name_has_a_maximum_length(submit):
    assert submit({}, student_name="A" * 10_000).status_code == 422


@known_issue
def test_BUG_008b_unknown_question_ids_are_rejected(submit):
    """Chei necunoscute în `answers` sunt ignorate silențios; ar trebui semnalate (400/422)."""
    assert submit({"q999": "A. ceva"}).status_code in (400, 422)
