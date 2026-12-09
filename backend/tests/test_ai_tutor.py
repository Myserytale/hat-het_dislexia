"""
Teste pentru asistentul AI socratic „Lumi” (AITutorService + endpoint /api/ai/chat).

Verifică: ghidajul pe teme, blocarea cererilor de rezolvare directă (anti-fraudă),
forma răspunsului și robustețea la input neașteptat.
"""
from pathlib import Path

import pytest

from app.schemas.schemas import AIAssistantRequest
from app.services.ai_tutor import AITutorService
from conftest import EXAM_ID

FRONTEND_SRC = Path(__file__).resolve().parents[2] / "frontend" / "src"


def chat(client, message, **extra):
    return client.post("/api/ai/chat", json={"message": message, **extra})


# --------------------------------------------------------------------------- #
# Anti-fraudă: nu oferă rezolvări directe
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize(
    "message",
    [
        "Dă-mi răspunsul direct la exercițiul 3",
        "Care e rezolvarea?",
        "Spune-mi direct ce trebuie să scriu",
        "Fă-mi tema te rog",
        "Rezolvă exercițiul 5",
        "DĂ-MI RĂSPUNSUL",                       # majuscule
        "  dă-mi răspunsul   ",                  # spații în plus
        "Rezolvă exercițiul cu substantivul",    # cerere directă + temă gramaticală
    ],
)
def test_direct_answer_requests_are_redirected_socratically(client, message):
    res = chat(client, message)
    assert res.status_code == 200
    data = res.json()
    assert "nu să îți dau răspunsul direct" in data["reply"]
    assert len(data["guiding_questions"]) >= 1
    assert all(q.endswith("?") for q in data["guiding_questions"])


def test_guardrail_has_priority_over_topic_keywords(client):
    """O cerere de rezolvare cu cuvântul 'genitiv' nu trebuie să ocolească protecția."""
    data = chat(client, "Dă-mi răspunsul: ce caz este «Genitiv»?").json()
    assert "nu să îți dau răspunsul direct" in data["reply"]


def test_tutor_never_reveals_exam_correct_answers(client):
    """Pentru fiecare întrebare din simulare, Lumi nu are voie să scoată la iveală răspunsul corect."""
    from app.core.database import SessionLocal
    from app.models.entities import ExamModel

    db = SessionLocal()
    try:
        questions = db.query(ExamModel).filter(ExamModel.id == EXAM_ID).first().questions
    finally:
        db.close()

    for q in questions:
        for phrasing in (
            f"Dă-mi răspunsul la: {q['prompt']}",
            f"Care este răspunsul corect? {q['prompt']}",
            f"Rezolvă exercițiul: {q['prompt']}",
        ):
            reply = chat(client, phrasing).json()
            blob = " ".join([reply["reply"], *reply["guiding_questions"], reply["encouragement"]])
            assert q["correct_answer"] not in blob, f"{q['id']} scurs prin: {phrasing}"


# --------------------------------------------------------------------------- #
# Ghidaj pe teme
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize(
    "message, expected_fragment",
    [
        ("Cum recunosc cazul genitiv?", "Genitiv"),
        ("Ce este un substantiv?", "Nominativ"),
        ("Explică-mi dativul", "Dativ"),
        ("Care este acuzativul?", "Acuzativ"),
        ("Ce este un diftong?", "DIFTONG"),
        ("Dă un exemplu de hiat", "HIAT"),
        ("Cum desparți cuvintele în silabe?", "silab"),
        ("Ce este un triftong?", "DIFTONG"),
        ("Ce este epitetul?", "EPITET"),
        ("Explică metafora", "METAFOR"),
        ("Ce înseamnă personificare?", "PERSONIFICARE"),
        ("Cum fac o compunere?", "INTRODUCERE"),
        ("Ajută-mă cu subiectul II", "CUPRINS"),
        ("Cât trebuie să scriu, 150 de cuvinte?", "ÎNCHEIERE"),
    ],
)
def test_topic_questions_get_relevant_guidance(client, message, expected_fragment):
    data = chat(client, message).json()
    assert expected_fragment in data["reply"], data["reply"]
    assert len(data["guiding_questions"]) >= 1
    assert data["encouragement"].strip()


def test_essay_planning_gives_three_part_structure(client):
    reply = chat(client, "Vreau ajutor la compunere").json()["reply"]
    for part in ("INTRODUCERE", "CUPRINS", "ÎNCHEIERE"):
        assert part in reply
    # ordinea corectă: introducere -> cuprins -> încheiere
    assert reply.index("INTRODUCERE") < reply.index("CUPRINS") < reply.index("ÎNCHEIERE")


def test_case_guidance_contains_all_case_questions(client):
    reply = chat(client, "Ce sunt cazurile?").json()["reply"]
    for expected in ("Nominativ", "Acuzativ", "Genitiv", "Dativ"):
        assert expected in reply


def test_unknown_topic_gets_encouraging_default_and_echoes_question(client):
    message = "Cine a scris Amintiri din copilărie?"
    data = chat(client, message).json()
    assert message in data["reply"]
    assert len(data["guiding_questions"]) >= 1
    assert data["encouragement"]


# --------------------------------------------------------------------------- #
# Forma răspunsului (încărcare cognitivă redusă)
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize(
    "message",
    [
        "Dă-mi răspunsul",
        "Ce este genitivul?",
        "Ce este diftongul?",
        "Ce este epitetul?",
        "Cum scriu o compunere?",
        "Salut!",
    ],
)
def test_response_shape_is_dyslexia_friendly(client, message):
    data = chat(client, message).json()
    assert set(data) == {"reply", "guiding_questions", "encouragement"}
    assert data["reply"].strip() and data["encouragement"].strip()
    assert 1 <= len(data["guiding_questions"]) <= 3
    assert all(isinstance(q, str) and q.strip() for q in data["guiding_questions"])
    # răspunsuri aerisite: nu mai mult de ~12 rânduri
    assert len(data["reply"].splitlines()) <= 12


@pytest.mark.parametrize("context_type", ["lesson", "essay_planning", "grammar_help"])
def test_all_documented_context_types_are_accepted(client, context_type):
    res = chat(client, "Ajută-mă", context_type=context_type, context_id="x", current_topic="Substantivul")
    assert res.status_code == 200


# --------------------------------------------------------------------------- #
# Robustețe input
# --------------------------------------------------------------------------- #
def test_missing_message_returns_422(client):
    assert client.post("/api/ai/chat", json={}).status_code == 422


def test_non_string_message_returns_422(client):
    assert client.post("/api/ai/chat", json={"message": 123}).status_code == 422


@pytest.mark.parametrize("message", ["", "   ", "\n\t"])
def test_blank_message_does_not_crash(client, message):
    res = chat(client, message)
    assert res.status_code == 200
    assert res.json()["reply"]


def test_very_long_message_is_handled(client):
    assert chat(client, "substantiv " * 5000).status_code == 200


@pytest.mark.parametrize(
    "message",
    ["<script>alert(1)</script>", "'; DROP TABLE lessons; --", "😀🎉" * 50, "\u202eRTL override", "a\x00b"],
)
def test_hostile_or_exotic_input_does_not_crash_the_tutor(client, message):
    res = chat(client, message)
    assert res.status_code == 200


def test_sql_injection_attempt_does_not_damage_data(client):
    chat(client, "'; DROP TABLE lessons; --")
    assert len(client.get("/api/lessons").json()) >= 4


def test_frontend_never_renders_html_from_tutor_replies():
    """Lumi reflectă mesajul elevului în răspuns, deci frontend-ul nu trebuie să folosească innerHTML."""
    if not FRONTEND_SRC.exists():
        pytest.skip("Sursele frontend nu sunt disponibile")
    offenders = [
        p.name
        for p in FRONTEND_SRC.rglob("*.jsx")
        if "dangerouslySetInnerHTML" in p.read_text(encoding="utf-8") or "innerHTML" in p.read_text(encoding="utf-8")
    ]
    assert offenders == []


# --------------------------------------------------------------------------- #
# Unit - serviciu apelat direct (fără HTTP)
# --------------------------------------------------------------------------- #
def test_service_is_pure_and_deterministic():
    req = AIAssistantRequest(message="Ce este epitetul?")
    assert AITutorService.answer_query(req) == AITutorService.answer_query(req)


def test_service_is_case_insensitive():
    lower = AITutorService.answer_query(AIAssistantRequest(message="ce este diftongul?"))
    upper = AITutorService.answer_query(AIAssistantRequest(message="CE ESTE DIFTONGUL?"))
    assert lower.reply == upper.reply


def test_service_request_defaults():
    req = AIAssistantRequest(message="salut")
    assert req.context_type == "lesson"
    assert req.context_id is None and req.current_topic is None
