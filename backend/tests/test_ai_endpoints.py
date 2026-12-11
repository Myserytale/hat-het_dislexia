import pytest

from types import SimpleNamespace
from unittest.mock import MagicMock

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api import ai_assistant


BASE_URL = "/api/ai"


# Fixtures

@pytest.fixture
def ai_enabled(monkeypatch):

    monkeypatch.setenv(
        "AI_ENABLED",
        "true"
    )


@pytest.fixture
def ai_disabled(monkeypatch):

    monkeypatch.setenv(
        "AI_ENABLED",
        "false"
    )


@pytest.fixture
def lesson():

    return SimpleNamespace(
        id="test-lesson-001",
        title="Substantivul",
        summary="Substantivul este o parte de vorbire.",
        chunks=[
            {
                "title": "Definiție",
                "content": (
                    "Substantivul denumește ființe, "
                    "lucruri și fenomene."
                )
            },
            {
                "title": "Genul",
                "content": (
                    "Masculin, feminin și neutru."
                )
            }
        ]
    )


@pytest.fixture
def mock_db(lesson):

    db = MagicMock()

    db.query.return_value.filter.return_value.first.return_value = (
        lesson
    )

    return db


@pytest.fixture
def api_client(mock_db):

    test_app = FastAPI()

    test_app.include_router(
        ai_assistant.router,
        prefix="/api"
    )

    def override_get_db():

        yield mock_db

    test_app.dependency_overrides[
        ai_assistant.get_db
    ] = override_get_db

    with TestClient(test_app) as client:

        yield client

    test_app.dependency_overrides.clear()


@pytest.fixture
def mock_simplifier(monkeypatch):

    original_class = ai_assistant.TextSimplifier

    instance = MagicMock()

    constructor = MagicMock(
        return_value=instance
    )

    constructor.MAX_TEXT_LENGTH = (
        original_class.MAX_TEXT_LENGTH
    )

    monkeypatch.setattr(
        ai_assistant,
        "TextSimplifier",
        constructor
    )

    return constructor, instance


@pytest.fixture
def mock_summary(monkeypatch):

    original_class = ai_assistant.SummaryGenerator

    instance = MagicMock()

    constructor = MagicMock(
        return_value=instance
    )

    constructor.MAX_TEXT_LENGTH = (
        original_class.MAX_TEXT_LENGTH
    )

    monkeypatch.setattr(
        ai_assistant,
        "SummaryGenerator",
        constructor
    )

    return constructor, instance


@pytest.fixture
def mock_quiz(monkeypatch):

    original_class = ai_assistant.QuizGenerator

    instance = MagicMock()

    constructor = MagicMock(
        return_value=instance
    )

    constructor.MAX_TEXT_LENGTH = (
        original_class.MAX_TEXT_LENGTH
    )

    monkeypatch.setattr(
        ai_assistant,
        "QuizGenerator",
        constructor
    )

    return constructor, instance


@pytest.fixture
def mock_schema(monkeypatch):

    original_class = ai_assistant.SchemaGenerator

    instance = MagicMock()

    constructor = MagicMock(
        return_value=instance
    )

    constructor.MAX_TEXT_LENGTH = (
        original_class.MAX_TEXT_LENGTH
    )

    constructor.MAX_CONCEPT_LENGTH = (
        original_class.MAX_CONCEPT_LENGTH
    )

    constructor.ALLOWED_MODES = (
        original_class.ALLOWED_MODES
    )

    constructor.SCHEMA_LIMITS = (
        original_class.SCHEMA_LIMITS
    )

    monkeypatch.setattr(
        ai_assistant,
        "SchemaGenerator",
        constructor
    )

    return constructor, instance


# Response fixtures

@pytest.fixture
def simplification_result():

    return {
        "original_text": "Copilul mergea anevoios.",
        "simplified_text": "Copilul mergea greu.",
        "key_words": ["copil"],
        "success": True
    }


@pytest.fixture
def summary_result():

    return {
        "summary": (
            "Substantivul denumește ființe, "
            "lucruri și fenomene."
        ),
        "main_ideas": [
            "Substantivele au trei genuri.",
            "Substantivul este o parte de vorbire."
        ],
        "key_words": [
            "substantiv",
            "gen"
        ],
        "memory_tip": (
            "Genurile sunt masculin, feminin și neutru."
        ),
        "success": True
    }


@pytest.fixture
def quiz_result():

    questions = [
        {
            "question": "Ce denumește substantivul?",
            "options": [
                "Ființe și lucruri",
                "Acțiuni",
                "Însușiri",
                "Relații"
            ],
            "correct_index": 0,
            "hint": "Gândește-te la rolul substantivului.",
            "explanation": (
                "Substantivul denumește ființe și lucruri."
            )
        },
        {
            "question": "Câte genuri au substantivele?",
            "options": [
                "Două",
                "Trei",
                "Patru",
                "Cinci"
            ],
            "correct_index": 1,
            "hint": "Enumeră genurile substantivului.",
            "explanation": (
                "Există trei genuri."
            )
        },
        {
            "question": "Care dintre acestea este un gen?",
            "options": [
                "Singular",
                "Plural",
                "Neutru",
                "Dativ"
            ],
            "correct_index": 2,
            "hint": "Deosebește genul de număr și caz.",
            "explanation": (
                "Neutru este un gen al substantivului."
            )
        },
        {
            "question": "Care este un alt gen al substantivului?",
            "options": [
                "Nominativ",
                "Plural",
                "Genitiv",
                "Feminin"
            ],
            "correct_index": 3,
            "hint": "Gândește-te la cele trei genuri.",
            "explanation": (
                "Feminin este un gen al substantivului."
            )
        },
        {
            "question": "Ce parte de vorbire denumește obiecte?",
            "options": [
                "Substantivul",
                "Verbul",
                "Adjectivul",
                "Conjuncția"
            ],
            "correct_index": 0,
            "hint": "Identifică partea de vorbire studiată.",
            "explanation": (
                "Substantivul poate denumi obiecte."
            )
        }
    ]

    return {
        "title": "Quiz despre substantiv",
        "questions": questions,
        "success": True
    }


@pytest.fixture
def schema_result():

    return {
        "title": "Substantivul",
        "nodes": [
            {
                "id": "root",
                "label": "Substantivul",
                "color": "#DCEFE2",
                "description": "Denumește ființe și lucruri."
            },
            {
                "id": "gen",
                "label": "Gen",
                "color": "#FCE4D6",
                "description": "Masculin, feminin și neutru."
            },
            {
                "id": "fiinte",
                "label": "Ființe",
                "color": "#E4E0F5",
                "description": "Persoane și animale."
            },
            {
                "id": "lucruri",
                "label": "Lucruri",
                "color": "#DCEBF7",
                "description": "Obiecte."
            }
        ],
        "edges": [
            {
                "from_node": "root",
                "to_node": "gen",
                "relation": "Are"
            },
            {
                "from_node": "root",
                "to_node": "fiinte",
                "relation": "Denumește"
            },
            {
                "from_node": "root",
                "to_node": "lucruri",
                "relation": "Denumește"
            }
        ],
        "success": True
    }


# AI disabled

@pytest.mark.parametrize(
    "endpoint, payload",
    [
        (
            "/simplify",
            {"text": "Text educațional."}
        ),
        (
            "/summarize",
            {"lesson_id": "test-lesson-001"}
        ),
        (
            "/generate-quiz",
            {"lesson_id": "test-lesson-001"}
        ),
        (
            "/generate-schema",
            {"lesson_id": "test-lesson-001"}
        )
    ]
)
def test_disabled_ai_returns_503(
    api_client,
    ai_disabled,
    mock_simplifier,
    mock_summary,
    mock_quiz,
    mock_schema,
    endpoint,
    payload
):

    response = api_client.post(
        BASE_URL + endpoint,
        json=payload
    )

    assert response.status_code == 503

    assert response.json()["detail"] == (
        "Funcționalitatea AI este indisponibilă."
    )

    mock_simplifier[0].assert_not_called()
    mock_summary[0].assert_not_called()
    mock_quiz[0].assert_not_called()
    mock_schema[0].assert_not_called()


# Missing request fields

@pytest.mark.parametrize(
    "endpoint",
    [
        "/simplify",
        "/summarize",
        "/generate-quiz"
    ]
)
def test_missing_required_fields(
    api_client,
    ai_enabled,
    endpoint
):

    response = api_client.post(
        BASE_URL + endpoint,
        json={}
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "endpoint",
    [
        "/chat",
        "/simplify",
        "/summarize",
        "/generate-quiz",
        "/generate-schema"
    ]
)
def test_missing_request_body(
    api_client,
    endpoint
):

    response = api_client.post(
        BASE_URL + endpoint
    )

    assert response.status_code == 422


# Text Simplifier endpoint

def test_simplify_success(
    api_client,
    ai_enabled,
    mock_simplifier,
    simplification_result
):

    constructor, instance = mock_simplifier

    instance.simplify.return_value = (
        simplification_result
    )

    response = api_client.post(
        BASE_URL + "/simplify",
        json={
            "text": "Copilul mergea anevoios."
        }
    )

    assert response.status_code == 200

    assert response.json() == (
        simplification_result
    )

    constructor.assert_called_once()

    instance.simplify.assert_called_once_with(
        "Copilul mergea anevoios."
    )


@pytest.mark.parametrize(
    "text",
    ["", " ", "   ", "\n", "\t"]
)
def test_simplify_empty_text(
    api_client,
    ai_enabled,
    mock_simplifier,
    text
):

    response = api_client.post(
        BASE_URL + "/simplify",
        json={"text": text}
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "Textul este gol."
    )

    mock_simplifier[0].assert_not_called()


def test_simplify_text_too_long(
    api_client,
    ai_enabled,
    mock_simplifier
):

    response = api_client.post(
        BASE_URL + "/simplify",
        json={"text": "a" * 6001}
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "Textul este prea lung."
    )

    mock_simplifier[0].assert_not_called()


def test_simplify_maximum_length(
    api_client,
    ai_enabled,
    mock_simplifier,
    simplification_result
):

    mock_simplifier[1].simplify.return_value = (
        simplification_result
    )

    response = api_client.post(
        BASE_URL + "/simplify",
        json={"text": "a" * 6000}
    )

    assert response.status_code == 200


def test_simplify_service_failure(
    api_client,
    ai_enabled,
    mock_simplifier
):

    mock_simplifier[1].simplify.side_effect = (
        RuntimeError("Service unavailable")
    )

    response = api_client.post(
        BASE_URL + "/simplify",
        json={"text": "Text educațional."}
    )

    assert response.status_code == 503

    assert response.json()["detail"] == (
        "Simplificarea textului este indisponibilă."
    )


def test_simplify_constructor_failure(
    api_client,
    ai_enabled,
    mock_simplifier
):

    mock_simplifier[0].side_effect = ValueError(
        "GROQ_API_KEY is missing"
    )

    response = api_client.post(
        BASE_URL + "/simplify",
        json={"text": "Text educațional."}
    )

    assert response.status_code == 503


def test_simplify_fallback(
    api_client,
    ai_enabled,
    mock_simplifier
):

    fallback = {
        "original_text": "Text original.",
        "simplified_text": "Text original.",
        "key_words": [],
        "success": False
    }

    mock_simplifier[1].simplify.return_value = (
        fallback
    )

    response = api_client.post(
        BASE_URL + "/simplify",
        json={"text": "Text original."}
    )

    assert response.status_code == 200

    assert response.json() == fallback


# Summary endpoint

def test_summary_success(
    api_client,
    ai_enabled,
    mock_summary,
    summary_result
):

    mock_summary[1].generate.return_value = (
        summary_result
    )

    response = api_client.post(
        BASE_URL + "/summarize",
        json={"lesson_id": "test-lesson-001"}
    )

    assert response.status_code == 200

    assert response.json() == summary_result

    mock_summary[0].assert_called_once()


def test_summary_receives_lesson_content(
    api_client,
    ai_enabled,
    mock_summary,
    summary_result,
    lesson,
    mock_db
):

    mock_summary[1].generate.return_value = (
        summary_result
    )

    response = api_client.post(
        BASE_URL + "/summarize",
        json={"lesson_id": lesson.id}
    )

    assert response.status_code == 200

    text = (
        mock_summary[1].generate.call_args.args[0]
    )

    assert lesson.title in text
    assert lesson.summary in text

    for chunk in lesson.chunks:

        assert chunk["title"] in text
        assert chunk["content"] in text

    mock_db.query.assert_called_once_with(
        ai_assistant.LessonModel
    )


def test_summary_excludes_quiz_content(
    api_client,
    ai_enabled,
    mock_summary,
    summary_result,
    lesson
):

    lesson.quiz = [
        {
            "question": "PRIVATE_QUIZ_QUESTION",
            "correct_index": 0
        }
    ]

    mock_summary[1].generate.return_value = (
        summary_result
    )

    response = api_client.post(
        BASE_URL + "/summarize",
        json={"lesson_id": lesson.id}
    )

    assert response.status_code == 200

    text = (
        mock_summary[1].generate.call_args.args[0]
    )

    assert "PRIVATE_QUIZ_QUESTION" not in text


def test_summary_lesson_not_found(
    api_client,
    ai_enabled,
    mock_db,
    mock_summary
):

    mock_db.query.return_value.filter.return_value.first.return_value = (
        None
    )

    response = api_client.post(
        BASE_URL + "/summarize",
        json={"lesson_id": "nonexistent"}
    )

    assert response.status_code == 404

    mock_summary[0].assert_not_called()


def test_summary_lesson_too_long(
    api_client,
    ai_enabled,
    mock_summary,
    lesson
):

    lesson.summary = "a" * 20001

    response = api_client.post(
        BASE_URL + "/summarize",
        json={"lesson_id": lesson.id}
    )

    assert response.status_code == 400

    mock_summary[0].assert_not_called()


def test_summary_without_chunks(
    api_client,
    ai_enabled,
    mock_summary,
    summary_result,
    lesson
):

    lesson.chunks = []

    mock_summary[1].generate.return_value = (
        summary_result
    )

    response = api_client.post(
        BASE_URL + "/summarize",
        json={"lesson_id": lesson.id}
    )

    assert response.status_code == 200

    mock_summary[1].generate.assert_called_once_with(
        lesson.title + "\n\n" + lesson.summary
    )


def test_summary_service_failure(
    api_client,
    ai_enabled,
    mock_summary
):

    mock_summary[1].generate.side_effect = (
        RuntimeError("Service unavailable")
    )

    response = api_client.post(
        BASE_URL + "/summarize",
        json={"lesson_id": "test-lesson-001"}
    )

    assert response.status_code == 503


def test_summary_constructor_failure(
    api_client,
    ai_enabled,
    mock_summary
):

    mock_summary[0].side_effect = ValueError(
        "GROQ_API_KEY is missing"
    )

    response = api_client.post(
        BASE_URL + "/summarize",
        json={"lesson_id": "test-lesson-001"}
    )

    assert response.status_code == 503


def test_summary_fallback(
    api_client,
    ai_enabled,
    mock_summary
):

    fallback = {
        "summary": "",
        "main_ideas": [],
        "key_words": [],
        "memory_tip": "",
        "success": False
    }

    mock_summary[1].generate.return_value = (
        fallback
    )

    response = api_client.post(
        BASE_URL + "/summarize",
        json={"lesson_id": "test-lesson-001"}
    )

    assert response.status_code == 200

    assert response.json() == fallback


# Quiz Generator endpoint

def test_quiz_success(
    api_client,
    ai_enabled,
    mock_quiz,
    quiz_result
):

    mock_quiz[1].generate.return_value = (
        quiz_result
    )

    response = api_client.post(
        BASE_URL + "/generate-quiz",
        json={"lesson_id": "test-lesson-001"}
    )

    assert response.status_code == 200

    assert response.json() == quiz_result

    assert len(response.json()["questions"]) == 5


def test_quiz_receives_lesson_content(
    api_client,
    ai_enabled,
    mock_quiz,
    quiz_result,
    lesson
):

    mock_quiz[1].generate.return_value = (
        quiz_result
    )

    response = api_client.post(
        BASE_URL + "/generate-quiz",
        json={"lesson_id": lesson.id}
    )

    assert response.status_code == 200

    text = (
        mock_quiz[1].generate.call_args.args[0]
    )

    assert lesson.title in text
    assert lesson.summary in text

    for chunk in lesson.chunks:

        assert chunk["title"] in text
        assert chunk["content"] in text


def test_quiz_excludes_existing_quiz(
    api_client,
    ai_enabled,
    mock_quiz,
    quiz_result,
    lesson
):

    lesson.quiz = [
        {
            "question": "PRIVATE_QUIZ_QUESTION",
            "correct_index": 0
        }
    ]

    mock_quiz[1].generate.return_value = (
        quiz_result
    )

    response = api_client.post(
        BASE_URL + "/generate-quiz",
        json={"lesson_id": lesson.id}
    )

    assert response.status_code == 200

    text = (
        mock_quiz[1].generate.call_args.args[0]
    )

    assert "PRIVATE_QUIZ_QUESTION" not in text


def test_quiz_lesson_not_found(
    api_client,
    ai_enabled,
    mock_db,
    mock_quiz
):

    mock_db.query.return_value.filter.return_value.first.return_value = (
        None
    )

    response = api_client.post(
        BASE_URL + "/generate-quiz",
        json={"lesson_id": "nonexistent"}
    )

    assert response.status_code == 404

    mock_quiz[0].assert_not_called()


def test_quiz_lesson_too_long(
    api_client,
    ai_enabled,
    mock_quiz,
    lesson
):

    lesson.summary = "a" * 20001

    response = api_client.post(
        BASE_URL + "/generate-quiz",
        json={"lesson_id": lesson.id}
    )

    assert response.status_code == 400

    mock_quiz[0].assert_not_called()


def test_quiz_service_failure(
    api_client,
    ai_enabled,
    mock_quiz
):

    mock_quiz[1].generate.side_effect = (
        RuntimeError("Service unavailable")
    )

    response = api_client.post(
        BASE_URL + "/generate-quiz",
        json={"lesson_id": "test-lesson-001"}
    )

    assert response.status_code == 503


def test_quiz_constructor_failure(
    api_client,
    ai_enabled,
    mock_quiz
):

    mock_quiz[0].side_effect = ValueError(
        "GROQ_API_KEY is missing"
    )

    response = api_client.post(
        BASE_URL + "/generate-quiz",
        json={"lesson_id": "test-lesson-001"}
    )

    assert response.status_code == 503


def test_quiz_fallback(
    api_client,
    ai_enabled,
    mock_quiz
):

    fallback = {
        "title": "",
        "questions": [],
        "success": False
    }

    mock_quiz[1].generate.return_value = (
        fallback
    )

    response = api_client.post(
        BASE_URL + "/generate-quiz",
        json={"lesson_id": "test-lesson-001"}
    )

    assert response.status_code == 200

    assert response.json() == fallback


# Schema Generator endpoint

def test_schema_lesson_mode(
    api_client,
    ai_enabled,
    mock_schema,
    schema_result,
    lesson
):

    mock_schema[1].generate.return_value = (
        schema_result
    )

    response = api_client.post(
        BASE_URL + "/generate-schema",
        json={
            "lesson_id": lesson.id,
            "mode": "lesson",
            "schema_type": "simple"
        }
    )

    assert response.status_code == 200

    assert response.json() == schema_result

    arguments = (
        mock_schema[1].generate.call_args.kwargs
    )

    assert arguments["mode"] == "lesson"
    assert arguments["schema_type"] == "simple"

    assert lesson.title in arguments["text"]
    assert lesson.summary in arguments["text"]


def test_schema_concept_mode(
    api_client,
    ai_enabled,
    mock_schema,
    schema_result
):

    mock_schema[1].generate.return_value = (
        schema_result
    )

    response = api_client.post(
        BASE_URL + "/generate-schema",
        json={
            "lesson_id": "test-lesson-001",
            "mode": "concept",
            "schema_type": "simple",
            "concept": "Genul neutru"
        }
    )

    assert response.status_code == 200

    arguments = (
        mock_schema[1].generate.call_args.kwargs
    )

    assert arguments["mode"] == "concept"
    assert arguments["concept"] == "Genul neutru"

    assert arguments["schema_type"] == "simple"


def test_schema_custom_mode(
    api_client,
    ai_enabled,
    mock_schema,
    mock_db,
    schema_result
):

    text = (
        "Maria a găsit un cățel "
        "și l-a dus acasă."
    )

    mock_schema[1].generate.return_value = (
        schema_result
    )

    response = api_client.post(
        BASE_URL + "/generate-schema",
        json={
            "mode": "custom",
            "schema_type": "simple",
            "custom_text": text
        }
    )

    assert response.status_code == 200

    mock_schema[1].generate.assert_called_once_with(
        text=text,
        mode="custom",
        schema_type="simple",
        concept=""
    )

    mock_db.query.assert_not_called()


def test_schema_default_settings(
    api_client,
    ai_enabled,
    mock_schema,
    schema_result
):

    mock_schema[1].generate.return_value = (
        schema_result
    )

    response = api_client.post(
        BASE_URL + "/generate-schema",
        json={"lesson_id": "test-lesson-001"}
    )

    assert response.status_code == 200

    arguments = (
        mock_schema[1].generate.call_args.kwargs
    )

    assert arguments["mode"] == "lesson"

    assert arguments["schema_type"] == "detailed"


@pytest.mark.parametrize(
    "mode",
    ["invalid", "exam", "", "LESSON"]
)
def test_schema_invalid_mode(
    api_client,
    ai_enabled,
    mock_schema,
    mode
):

    response = api_client.post(
        BASE_URL + "/generate-schema",
        json={
            "lesson_id": "test-lesson-001",
            "mode": mode
        }
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "Mod de generare invalid."
    )

    mock_schema[0].assert_not_called()


@pytest.mark.parametrize(
    "schema_type",
    ["invalid", "", "SIMPLE"]
)
def test_schema_invalid_type(
    api_client,
    ai_enabled,
    mock_schema,
    schema_type
):

    response = api_client.post(
        BASE_URL + "/generate-schema",
        json={
            "lesson_id": "test-lesson-001",
            "schema_type": schema_type
        }
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "Tip de schemă invalid."
    )

    mock_schema[0].assert_not_called()


@pytest.mark.parametrize(
    "concept",
    [None, "", " ", "   ", "\n"]
)
def test_schema_missing_concept(
    api_client,
    ai_enabled,
    mock_schema,
    concept
):

    response = api_client.post(
        BASE_URL + "/generate-schema",
        json={
            "lesson_id": "test-lesson-001",
            "mode": "concept",
            "concept": concept
        }
    )

    assert response.status_code == 400

    mock_schema[0].assert_not_called()


def test_schema_concept_too_long(
    api_client,
    ai_enabled,
    mock_schema
):

    response = api_client.post(
        BASE_URL + "/generate-schema",
        json={
            "lesson_id": "test-lesson-001",
            "mode": "concept",
            "concept": "a" * 201
        }
    )

    assert response.status_code == 400

    mock_schema[0].assert_not_called()


@pytest.mark.parametrize(
    "custom_text",
    [None, "", " ", "   ", "\n"]
)
def test_schema_missing_custom_text(
    api_client,
    ai_enabled,
    mock_schema,
    custom_text
):

    response = api_client.post(
        BASE_URL + "/generate-schema",
        json={
            "mode": "custom",
            "custom_text": custom_text
        }
    )

    assert response.status_code == 400

    mock_schema[0].assert_not_called()


def test_schema_custom_text_too_long(
    api_client,
    ai_enabled,
    mock_schema
):

    response = api_client.post(
        BASE_URL + "/generate-schema",
        json={
            "mode": "custom",
            "custom_text": "a" * 20001
        }
    )

    assert response.status_code == 400

    mock_schema[0].assert_not_called()


@pytest.mark.parametrize(
    "mode",
    ["lesson", "concept"]
)
def test_schema_requires_lesson(
    api_client,
    ai_enabled,
    mock_schema,
    mode
):

    response = api_client.post(
        BASE_URL + "/generate-schema",
        json={
            "mode": mode,
            "concept": "Substantivul"
        }
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "Selectează o lecție."
    )

    mock_schema[0].assert_not_called()


@pytest.mark.parametrize(
    "mode",
    ["lesson", "concept"]
)
def test_schema_lesson_not_found(
    api_client,
    ai_enabled,
    mock_db,
    mock_schema,
    mode
):

    mock_db.query.return_value.filter.return_value.first.return_value = (
        None
    )

    response = api_client.post(
        BASE_URL + "/generate-schema",
        json={
            "lesson_id": "nonexistent",
            "mode": mode,
            "concept": "Substantivul"
        }
    )

    assert response.status_code == 404

    mock_schema[0].assert_not_called()


def test_schema_lesson_too_long(
    api_client,
    ai_enabled,
    mock_schema,
    lesson
):

    lesson.summary = "a" * 20001

    response = api_client.post(
        BASE_URL + "/generate-schema",
        json={
            "lesson_id": lesson.id
        }
    )

    assert response.status_code == 400

    mock_schema[0].assert_not_called()


def test_schema_empty_educational_material(
    api_client,
    ai_enabled,
    mock_schema,
    lesson
):

    lesson.title = ""
    lesson.summary = ""
    lesson.chunks = []

    response = api_client.post(
        BASE_URL + "/generate-schema",
        json={"lesson_id": lesson.id}
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "Materialul educațional este gol."
    )

    mock_schema[0].assert_not_called()


def test_schema_handles_missing_summary(
    api_client,
    ai_enabled,
    mock_schema,
    schema_result,
    lesson
):

    lesson.summary = None

    mock_schema[1].generate.return_value = (
        schema_result
    )

    response = api_client.post(
        BASE_URL + "/generate-schema",
        json={"lesson_id": lesson.id}
    )

    assert response.status_code == 200

    arguments = (
        mock_schema[1].generate.call_args.kwargs
    )

    assert lesson.title in arguments["text"]


def test_schema_handles_null_chunk_content(
    api_client,
    ai_enabled,
    mock_schema,
    schema_result,
    lesson
):

    lesson.chunks.append({
        "title": None,
        "content": None
    })

    mock_schema[1].generate.return_value = (
        schema_result
    )

    response = api_client.post(
        BASE_URL + "/generate-schema",
        json={"lesson_id": lesson.id}
    )

    assert response.status_code == 200

    arguments = (
        mock_schema[1].generate.call_args.kwargs
    )

    assert "None" not in arguments["text"]


def test_schema_strips_custom_text(
    api_client,
    ai_enabled,
    mock_schema,
    schema_result
):

    mock_schema[1].generate.return_value = (
        schema_result
    )

    response = api_client.post(
        BASE_URL + "/generate-schema",
        json={
            "mode": "custom",
            "schema_type": "simple",
            "custom_text": "   Text educațional.   "
        }
    )

    assert response.status_code == 200

    arguments = (
        mock_schema[1].generate.call_args.kwargs
    )

    assert arguments["text"] == (
        "Text educațional."
    )


def test_schema_strips_concept(
    api_client,
    ai_enabled,
    mock_schema,
    schema_result
):

    mock_schema[1].generate.return_value = (
        schema_result
    )

    response = api_client.post(
        BASE_URL + "/generate-schema",
        json={
            "lesson_id": "test-lesson-001",
            "mode": "concept",
            "concept": "   Genul neutru   "
        }
    )

    assert response.status_code == 200

    arguments = (
        mock_schema[1].generate.call_args.kwargs
    )

    assert arguments["concept"] == (
        "Genul neutru"
    )


def test_schema_service_failure(
    api_client,
    ai_enabled,
    mock_schema
):

    mock_schema[1].generate.side_effect = (
        RuntimeError("Service unavailable")
    )

    response = api_client.post(
        BASE_URL + "/generate-schema",
        json={"lesson_id": "test-lesson-001"}
    )

    assert response.status_code == 503


def test_schema_value_error(
    api_client,
    ai_enabled,
    mock_schema
):

    mock_schema[1].generate.side_effect = (
        ValueError("Material invalid.")
    )

    response = api_client.post(
        BASE_URL + "/generate-schema",
        json={"lesson_id": "test-lesson-001"}
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "Material invalid."
    )


def test_schema_fallback(
    api_client,
    ai_enabled,
    mock_schema
):

    fallback = {
        "title": "",
        "nodes": [],
        "edges": [],
        "success": False
    }

    mock_schema[1].generate.return_value = (
        fallback
    )

    response = api_client.post(
        BASE_URL + "/generate-schema",
        json={"lesson_id": "test-lesson-001"}
    )

    assert response.status_code == 200

    assert response.json() == fallback


# HTTP methods

@pytest.mark.parametrize(
    "endpoint",
    [
        "/chat",
        "/simplify",
        "/summarize",
        "/generate-quiz",
        "/generate-schema"
    ]
)
def test_get_method_is_not_allowed(
    api_client,
    endpoint
):

    response = api_client.get(
        BASE_URL + endpoint
    )

    assert response.status_code == 405