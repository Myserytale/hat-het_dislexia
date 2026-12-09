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
    orders = [l["order"] for l in client.get("/api/lessons").json()]
    assert orders == sorted(orders)


def test_lesson_ids_are_unique(client):
    ids = [l["id"] for l in client.get("/api/lessons").json()]
    assert len(ids) == len(set(ids))


@pytest.mark.parametrize("category", ["Morfologie", "Fonetică", "Literatură", "Redactare"])
def test_filter_lessons_by_category(client, category):
    res = client.get("/api/lessons", params={"category": category})
    assert res.status_code == 200
    data = res.json()
    assert data, f"categoria {category} nu are lecții"
    assert all(l["category"] == category for l in data)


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

