"""
Teste de securitate și adaptări pentru Modul de Examen.

- Răspunsurile corecte nu trebuie să ajungă la elev în timpul simulării.
- Adaptările CES: +60 minute (180 total), fără asistent AI în examen.
- Contract API (CORS, 404, OpenAPI).
"""
import json
import re
from pathlib import Path

import pytest

from conftest import CORRECT_MC_ANSWERS, EXAM_ID

FRONTEND_SRC = Path(__file__).resolve().parents[2] / "frontend" / "src"


# --------------------------------------------------------------------------- #
# Răspunsurile corecte nu se scurg în timpul examenului
# --------------------------------------------------------------------------- #
def test_exam_detail_hides_every_correct_answer(client):
    exam = client.get(f"/api/exams/{EXAM_ID}").json()
    assert exam["questions"], "simularea trebuie să conțină întrebări"
    assert all(q["correct_answer"] is None for q in exam["questions"])


def test_exam_detail_raw_payload_does_not_contain_correct_answers(client):
    """Verificare pe textul brut al răspunsului, nu doar pe câmpul `correct_answer`."""
    raw = client.get(f"/api/exams/{EXAM_ID}").text
    payload = json.loads(raw)
    # Opțiunile pot conține textul răspunsului, dar niciun câmp nu trebuie să îl marcheze
    assert '"correct_answer":"' not in raw.replace(" ", "")
    assert "correct_index" not in raw
    assert payload["questions"][0]["options"]


@pytest.mark.parametrize(
    "exam_id", ["simulare-en-romana-model-1", "simulare-en-romana-model-2", "simulare-en-romana-model-3"]
)
def test_no_simulation_leaks_answers_keywords_or_accepted_variants(client, exam_id):
    """Short-answer variants and essay keywords are as secret as the correct answer (all 3 simulations)."""
    questions = client.get(f"/api/exams/{exam_id}").json()["questions"]
    for field in ("correct_answer", "accepted_answers", "essay_keywords"):
        assert all(q.get(field) is None for q in questions), field


def test_exam_list_does_not_expose_questions_or_answers(client):
    exams = client.get("/api/exams").json()
    assert exams
    for exam in exams:
        assert "questions" not in exam
        assert "reading_text" not in exam


def test_exam_detail_openapi_has_no_secret_marker_other_than_nullable_field(client):
    schema = client.get("/openapi.json").json()
    question_schema = schema["components"]["schemas"]["ExamQuestion"]
    # câmpul trebuie să rămână opțional (None în modul de examen)
    assert "correct_answer" not in question_schema.get("required", [])


# --------------------------------------------------------------------------- #
# Adaptări CES
# --------------------------------------------------------------------------- #
def test_exam_has_ces_extra_time_of_exactly_60_minutes(client):
    exam = client.get(f"/api/exams/{EXAM_ID}").json()
    assert exam["standard_duration_minutes"] == 120
    assert exam["accommodated_duration_minutes"] == 180
    assert exam["accommodated_duration_minutes"] - exam["standard_duration_minutes"] == 60


def test_default_preference_extra_time_matches_exam_accommodation(client, reset_preferences):
    exam = client.get(f"/api/exams/{EXAM_ID}").json()
    prefs = client.get("/api/preferences").json()
    assert (
        exam["standard_duration_minutes"] + prefs["extra_time_minutes"]
        == exam["accommodated_duration_minutes"]
    )


def test_exam_provides_audio_text_for_reading_support(client):
    exam = client.get(f"/api/exams/{EXAM_ID}").json()
    assert exam["reading_text"]["audio_text"].strip()
    assert exam["reading_text"]["paragraphs"]


def test_exam_structure_follows_official_sections(client):
    exam = client.get(f"/api/exams/{EXAM_ID}").json()
    sections = {q["section"] for q in exam["questions"]}
    assert sections == {"Subiectul I - A", "Subiectul I - B", "Subiectul II"}
    essay = [q for q in exam["questions"] if q["type"] == "essay"]
    assert len(essay) == 1 and essay[0]["section"] == "Subiectul II"


def test_exam_mode_page_has_no_ai_assistant(client):
    """Regulă CES: fără asistent AI pe durata examenului (verificare statică pe frontend)."""
    exam_page = FRONTEND_SRC / "pages" / "ExamMode.jsx"
    if not exam_page.exists():
        pytest.skip("Sursele frontend nu sunt disponibile")
    source = exam_page.read_text(encoding="utf-8")
    assert "AiTutorDrawer" not in source
    assert "/ai/chat" not in source


def test_exam_mode_page_does_not_read_answers_from_the_question_payload():
    """Pagina de examen nu citește `correct_answer` din întrebare (e ascuns de server).

    Este permisă citirea din `mistake.correct_answer`, care vine doar după trimiterea răspunsului.
    """
    exam_page = FRONTEND_SRC / "pages" / "ExamMode.jsx"
    if not exam_page.exists():
        pytest.skip("Sursele frontend nu sunt disponibile")
    source = exam_page.read_text(encoding="utf-8")
    assert not re.search(r"\b(question|q)\.correct_answer\b", source)


# --------------------------------------------------------------------------- #
# Contract API
# --------------------------------------------------------------------------- #
def test_unknown_exam_returns_404_with_romanian_message(client):
    res = client.get("/api/exams/nu-exista")
    assert res.status_code == 404
    assert "nu a fost găsită" in res.json()["detail"]


def test_exam_list_contains_the_seeded_simulation(client):
    ids = [e["id"] for e in client.get("/api/exams").json()]
    assert EXAM_ID in ids


def test_exam_not_leaked_through_results_endpoint_before_submission(client):
    """Un result_id ghicit nu trebuie să returneze date (404)."""
    assert client.get("/api/exams/results/00000000").status_code == 404


def test_correct_answers_only_revealed_after_submission(client, submit):
    body = submit({}).json()
    revealed = {m["question_id"]: m["correct_answer"] for m in body["mistakes"] if m["question_id"] != "q8"}
    assert revealed == CORRECT_MC_ANSWERS


def test_health_endpoint_reports_version(client):
    from app.core.config import settings

    body = client.get("/health").json()
    assert body["status"] == "healthy"
    assert body["version"] == settings.VERSION


def test_openapi_documents_all_public_routes(client):
    paths = client.get("/openapi.json").json()["paths"]
    expected = {
        "/health",
        "/api/lessons",
        "/api/lessons/{lesson_id}",
        "/api/exams",
        "/api/exams/{exam_id}",
        "/api/exams/submit",
        "/api/exams/results/{result_id}",
        "/api/preferences",
        "/api/ai/chat",
    }
    assert expected <= set(paths)


def test_cors_allows_frontend_dev_origin(client):
    res = client.options(
        "/api/lessons",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert res.status_code == 200
    assert res.headers.get("access-control-allow-origin") in ("*", "http://localhost:5173")


def test_unknown_api_route_returns_404(client):
    assert client.get("/api/nu-exista").status_code == 404


def test_spa_fallback_never_serves_files_outside_dist(client):
    """With a built frontend, /{path} serves dist/ files only: `..` cannot reach backend sources."""
    for path in ("/..%2F..%2Fbackend%2Fapp%2Fmain.py", "/%2e%2e/%2e%2e/backend/requirements.txt"):
        response = client.get(path)
        assert "fastapi" not in response.text.lower()


def test_wrong_http_method_returns_405(client):
    assert client.delete("/api/lessons").status_code == 405
    assert client.get("/api/exams/submit").status_code in (404, 405)


def test_cors_origins_can_be_set_as_comma_separated_env(monkeypatch):
    from app.core.config import Settings

    monkeypatch.setenv("CORS_ORIGINS", "https://scoala.ro, https://app.scoala.ro")
    assert Settings().CORS_ORIGINS == ["https://scoala.ro", "https://app.scoala.ro"]
