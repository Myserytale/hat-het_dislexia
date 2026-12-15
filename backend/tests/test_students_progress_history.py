"""Issue #1: student scoping, exam history, lesson progress, lesson filters, short-answer grading."""
import pytest

from conftest import CORRECT_MC_ANSWERS, EXAM_ID, make_essay
from app.services.exam_service import ExamService


@pytest.fixture
def student(client):
    res = client.post("/api/students", json={"display_name": "Ana"})
    assert res.status_code == 201
    return {"X-Student-Id": res.json()["id"]}


# --------------------------------------------------------------------------- #
# Short answer & multiple choice grading
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("answer", [
    "Nominativ", "nominativ", "  NOMINATIV ", "Nominativ.", "nomniativ",  # swapped letters (dyslexic slip)
    "Nominatv",  # one missing letter
])
def test_short_answer_tolerates_case_punctuation_and_one_slip(answer):
    assert ExamService.is_correct_answer(answer, "Nominativ", "short_answer")


@pytest.mark.parametrize("answer, correct", [
    ("campie", "câmpie"), ("tara", "țară"), ("Ştefan", "Ștefan"), ("ãlbină", "albină"), ("pasa", "pasă"),
])
def test_short_answer_is_diacritic_insensitive(answer, correct):
    assert ExamService.is_correct_answer(answer, correct, "short_answer")


@pytest.mark.parametrize("answer, correct", [
    ("diftong", "triftong"), ("Acuzativ", "Nominativ"), ("hiat", "hait"), ("", "Nominativ"),
])
def test_short_answer_rejects_different_words(answer, correct):
    assert not ExamService.is_correct_answer(answer, correct, "short_answer")


@pytest.mark.parametrize("answer, ok", [
    ("B", True), ("b)", True), ("B. Epitet", True), ("epitet", True),
    ("A", False), ("B. Comparație", False), ("Bla", False),
])
def test_multiple_choice_matching(answer, ok):
    assert ExamService.is_correct_answer(answer, "B. Epitet", "multiple_choice") is ok


# --------------------------------------------------------------------------- #
# Persisted results & history
# --------------------------------------------------------------------------- #
def test_result_persists_feedback_duration_and_accommodations(client, student):
    payload = {
        "exam_id": EXAM_ID, "student_name": "Ana", "answers": {**CORRECT_MC_ANSWERS, "q8": make_essay(150)},
        "duration_seconds": 5400, "accommodations_used": {"extra_time_minutes": 60, "audio": True},
    }
    body = client.post("/api/exams/submit", json=payload, headers=student).json()
    saved = client.get(f"/api/exams/results/{body['result_id']}").json()
    assert saved["feedback_message"] == body["feedback_message"]
    assert saved["feedback_message"] != "Raport salvat din simularea anterioară."
    assert saved["duration_seconds"] == 5400
    assert saved["accommodations_used"] == {"extra_time_minutes": 60, "audio": True}
    assert saved["student_id"] == student["X-Student-Id"]
    assert saved["created_at"]


def test_history_is_scoped_to_student_and_reports_kpis(client, student):
    submit = lambda answers: client.post(  # noqa: E731
        "/api/exams/submit", json={"exam_id": EXAM_ID, "student_name": "Ana", "answers": answers}, headers=student)
    first = submit({}).json()["total_score"]
    last = submit({**CORRECT_MC_ANSWERS, "q8": make_essay(150)}).json()["total_score"]

    history = client.get("/api/exams/results", headers=student).json()
    assert [a["total_score"] for a in history["attempts"]] == [last, first]  # newest first
    stats = history["stats"]
    assert stats["attempts"] == 2
    assert stats["best_score"] == last
    assert stats["first_score"] == first and stats["latest_score"] == last
    assert stats["improvement"] == pytest.approx(last - first)
    assert stats["average_score"] == pytest.approx((first + last) / 2, abs=0.05)

    other = client.post("/api/students", json={}).json()["id"]
    assert client.get("/api/exams/results", headers={"X-Student-Id": other}).json()["stats"]["attempts"] == 0
    assert client.get("/api/exams/results?exam_id=nu-exista", headers=student).json()["attempts"] == []


def test_history_filter_by_student_name(client, submit):
    submit({}, student_name="Nume Unic QA")
    body = client.get("/api/exams/results", params={"student_name": "Nume Unic QA"}).json()
    assert body["attempts"] and all(a["student_name"] == "Nume Unic QA" for a in body["attempts"])


@pytest.mark.parametrize("bad_id", ["../etc", "a b", "x" * 65, "<script>"])
def test_invalid_student_header_is_rejected(client, bad_id):
    assert client.get("/api/preferences", headers={"X-Student-Id": bad_id}).status_code == 422


def test_unknown_student_profile_returns_404(client):
    assert client.get("/api/students/nu-exista").status_code == 404


# --------------------------------------------------------------------------- #
# Preferences per student
# --------------------------------------------------------------------------- #
def test_preferences_are_isolated_per_student(client, student, reset_preferences):
    from conftest import DEFAULT_PREFERENCES

    client.put("/api/preferences", json={**DEFAULT_PREFERENCES, "font_size": 28}, headers=student)
    assert client.get("/api/preferences", headers=student).json()["font_size"] == 28
    assert client.get("/api/preferences").json()["font_size"] == DEFAULT_PREFERENCES["font_size"]


# --------------------------------------------------------------------------- #
# Lesson progress
# --------------------------------------------------------------------------- #
def test_progress_roundtrip_and_overview(client, student):
    lessons = client.get("/api/lessons").json()
    lesson_id = lessons[0]["id"]
    empty = client.get("/api/progress", headers=student).json()
    assert empty["completed_lessons"] == 0 and empty["total_lessons"] == len(lessons)

    res = client.put(f"/api/progress/{lesson_id}", headers=student,
                     json={"completed_chunks": [2, 1, 1], "quiz_scores": {"1": True}, "completed": True})
    assert res.status_code == 200
    assert res.json()["completed_chunks"] == [1, 2]

    overview = client.get("/api/progress", headers=student).json()
    assert overview["completed_lessons"] == 1
    assert overview["percent_complete"] == pytest.approx(round(100 / len(lessons), 1))
    assert overview["items"][0]["quiz_scores"] == {"1": True}


def test_progress_counts_completed_recommended_lessons(client, student):
    result = client.post("/api/exams/submit", headers=student,
                         json={"exam_id": EXAM_ID, "answers": {}}).json()
    recommended = [r["lesson_id"] for r in result["recommendations"]]
    client.put(f"/api/progress/{recommended[0]}", headers=student, json={"completed": True})
    overview = client.get("/api/progress", headers=student).json()
    assert overview["recommended_lessons"] == recommended
    assert overview["recommended_completed"] == 1


def test_progress_validation(client, student):
    assert client.put("/api/progress/nu-exista", headers=student, json={}).status_code == 404
    lesson_id = client.get("/api/lessons").json()[0]["id"]
    assert client.put(f"/api/progress/{lesson_id}", headers=student,
                      json={"completed_chunks": [99]}).status_code == 422


# --------------------------------------------------------------------------- #
# Lesson search & filters
# --------------------------------------------------------------------------- #
def test_lessons_search_ignores_diacritics_and_case(client):
    ids = [lesson["id"] for lesson in client.get("/api/lessons", params={"q": "SILABA"}).json()]
    assert "fonetica-diftong-triftong-hiat" in ids


def test_lessons_filter_by_tag_and_difficulty(client):
    by_tag = client.get("/api/lessons", params={"tag": "fonetica"}).json()
    assert [lesson["id"] for lesson in by_tag] == ["fonetica-diftong-triftong-hiat"]
    difficulty = client.get("/api/lessons").json()[0]["difficulty"]
    assert all(lesson["difficulty"] == difficulty
               for lesson in client.get("/api/lessons", params={"difficulty": difficulty}).json())
    assert client.get("/api/lessons", params={"q": "zzzz-nimic"}).json() == []


def test_exam_payload_hides_rubric_keywords(client):
    for q in client.get(f"/api/exams/{EXAM_ID}").json()["questions"]:
        assert q["correct_answer"] is None and q["essay_keywords"] is None and q["accepted_answers"] is None


def test_concurrent_first_requests_for_new_student_do_not_fail(client):
    """First visit: preferences + progress requests arrive in parallel with a brand-new student id."""
    from concurrent.futures import ThreadPoolExecutor

    headers = {"X-Student-Id": "concurrent-new-student"}
    calls = [lambda: client.get("/api/preferences", headers=headers),
             lambda: client.get("/api/progress", headers=headers)] * 4
    with ThreadPoolExecutor(max_workers=8) as pool:
        statuses = [f.result().status_code for f in [pool.submit(c) for c in calls]]
    assert statuses == [200] * len(calls)
