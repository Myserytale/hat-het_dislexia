import json

from types import SimpleNamespace
from unittest.mock import MagicMock

import httpx
import pytest

from groq import (
    APIConnectionError,
    APITimeoutError,
    RateLimitError
)

from app.services.ai.llm_client import LLMClient
from app.services.ai.guardrails import Guardrails
from app.services.ai.context_manager import ContextManager
from app.services.ai.prompts import SYSTEM_PROMPT


# Fixtures

@pytest.fixture
def valid_response():

    return {
        "reply": (
            "Diftongul este format dintr-o vocală "
            "și o semivocală."
        ),
        "guiding_questions": [
            "Poți identifica un diftong?",
            "În ce silabă apare?"
        ],
        "encouragement": "Continuă, te descurci bine!"
    }


@pytest.fixture
def mock_groq(monkeypatch):

    monkeypatch.setenv(
        "GROQ_API_KEY",
        "fake-test-api-key"
    )

    monkeypatch.setenv(
        "GROQ_MODEL",
        "openai/gpt-oss-120b"
    )

    groq_instance = MagicMock()

    groq_constructor = MagicMock(
        return_value=groq_instance
    )

    monkeypatch.setattr(
        "app.services.ai.llm_client.Groq",
        groq_constructor
    )

    return groq_constructor, groq_instance


@pytest.fixture
def mock_knowledge(monkeypatch):

    static_retrieval = MagicMock(
        return_value=""
    )

    database_retrieval = MagicMock(
        return_value=""
    )

    monkeypatch.setattr(
        "app.services.ai.llm_client.KnowledgeBase.retrieve",
        static_retrieval
    )

    monkeypatch.setattr(
        "app.services.ai.llm_client.KnowledgeBase.retrieve_from_database",
        database_retrieval
    )

    return static_retrieval, database_retrieval


@pytest.fixture
def isolated_context(monkeypatch):

    manager = ContextManager()

    monkeypatch.setattr(
        "app.services.ai.llm_client.context_manager",
        manager
    )

    return manager


@pytest.fixture
def llm_client(
    mock_groq,
    mock_knowledge,
    isolated_context
):

    return LLMClient()


# Mock response helpers

def make_raw_response(content):

    return SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(
                    content=content
                )
            )
        ]
    )


def make_json_response(data):

    return make_raw_response(
        json.dumps(data, ensure_ascii=False)
    )


def get_completion_mock(mock_groq):

    _, instance = mock_groq

    return instance.chat.completions.create


# Initialization tests

def test_client_initialization(mock_groq):

    constructor, instance = mock_groq

    client = LLMClient()

    assert client.client is instance

    constructor.assert_called_once_with(
        api_key="fake-test-api-key",
        timeout=30.0,
        max_retries=0
    )


def test_default_model(mock_groq, monkeypatch):

    monkeypatch.delenv(
        "GROQ_MODEL",
        raising=False
    )

    client = LLMClient()

    assert client.model == "openai/gpt-oss-120b"


def test_custom_model(mock_groq, monkeypatch):

    monkeypatch.setenv(
        "GROQ_MODEL",
        "custom-test-model"
    )

    client = LLMClient()

    assert client.model == "custom-test-model"


@pytest.mark.parametrize(
    "api_key",
    [
        None,
        ""
    ]
)
def test_missing_api_key(
    mock_groq,
    monkeypatch,
    api_key
):

    if api_key is None:

        monkeypatch.delenv(
            "GROQ_API_KEY",
            raising=False
        )

    else:

        monkeypatch.setenv(
            "GROQ_API_KEY",
            api_key
        )

    with pytest.raises(
        ValueError,
        match="GROQ_API_KEY is missing"
    ):

        LLMClient()

    mock_groq[0].assert_not_called()


def test_maximum_attempts(llm_client):

    assert llm_client.MAX_ATTEMPTS == 2


# Successful generation

def test_successful_response(
    llm_client,
    mock_groq,
    valid_response
):

    completion = get_completion_mock(mock_groq)

    completion.return_value = make_json_response(
        valid_response
    )

    result = llm_client.generate_response(
        "Ce este un diftong?"
    )

    assert result == valid_response

    completion.assert_called_once()


def test_request_parameters(
    llm_client,
    mock_groq,
    valid_response
):

    completion = get_completion_mock(mock_groq)

    completion.return_value = make_json_response(
        valid_response
    )

    llm_client.generate_response(
        "Ce este un diftong?"
    )

    arguments = completion.call_args.kwargs

    assert arguments["model"] == (
        "openai/gpt-oss-120b"
    )

    assert arguments["temperature"] == 0.2

    assert arguments["response_format"] == {
        "type": "json_object"
    }


def test_system_prompt_is_included(
    llm_client,
    mock_groq,
    valid_response
):

    completion = get_completion_mock(mock_groq)

    completion.return_value = make_json_response(
        valid_response
    )

    llm_client.generate_response(
        "Ce este un diftong?"
    )

    messages = completion.call_args.kwargs["messages"]

    assert messages[0]["role"] == "system"

    assert SYSTEM_PROMPT in messages[0]["content"]


def test_user_message_is_included(
    llm_client,
    mock_groq,
    valid_response
):

    completion = get_completion_mock(mock_groq)

    completion.return_value = make_json_response(
        valid_response
    )

    llm_client.generate_response(
        "Ce este un diftong?"
    )

    messages = completion.call_args.kwargs["messages"]

    assert messages[-1] == {
        "role": "user",
        "content": "Ce este un diftong?"
    }


def test_user_message_is_trimmed(
    llm_client,
    mock_groq,
    valid_response
):

    completion = get_completion_mock(mock_groq)

    completion.return_value = make_json_response(
        valid_response
    )

    llm_client.generate_response(
        "   Ce este un diftong?   "
    )

    messages = completion.call_args.kwargs["messages"]

    assert messages[-1]["content"] == (
        "Ce este un diftong?"
    )


# Input validation

@pytest.mark.parametrize(
    "message",
    [
        "",
        "   ",
        "\n",
        "a" * 4001
    ]
)
def test_invalid_input_does_not_call_groq(
    llm_client,
    mock_groq,
    mock_knowledge,
    message
):

    completion = get_completion_mock(mock_groq)

    with pytest.raises(ValueError):

        llm_client.generate_response(message)

    completion.assert_not_called()

    mock_knowledge[0].assert_not_called()
    mock_knowledge[1].assert_not_called()


# Guardrail integration

@pytest.mark.parametrize(
    "message",
    [
        "Dă-mi răspunsul direct",
        "Rezolvă exercițiul 3",
        "Fă-mi tema",
        "Scrie-mi compunerea",
        "DĂ-MI RĂSPUNSUL",
        "Da-mi raspunsul"
    ]
)
def test_direct_answer_requests_do_not_call_groq(
    llm_client,
    mock_groq,
    mock_knowledge,
    message
):

    completion = get_completion_mock(mock_groq)

    result = llm_client.generate_response(message)

    assert result == Guardrails.guided_response()

    completion.assert_not_called()

    mock_knowledge[0].assert_not_called()
    mock_knowledge[1].assert_not_called()


def test_direct_answer_does_not_modify_history(
    llm_client,
    isolated_context
):

    llm_client.generate_response(
        "Dă-mi răspunsul direct",
        session_id="session-1"
    )

    assert isolated_context.get_history(
        "session-1"
    ) == []


# Knowledge Base integration

def test_static_knowledge_is_included(
    llm_client,
    mock_groq,
    mock_knowledge,
    valid_response
):

    static, database = mock_knowledge

    static.return_value = (
        "Diftong: O vocală și o semivocală."
    )

    completion = get_completion_mock(mock_groq)

    completion.return_value = make_json_response(
        valid_response
    )

    llm_client.generate_response(
        "Ce este un diftong?"
    )

    system_message = (
        completion.call_args.kwargs["messages"][0]["content"]
    )

    assert "Diftong: O vocală și o semivocală." in system_message


def test_database_knowledge_is_included(
    llm_client,
    mock_groq,
    mock_knowledge,
    valid_response
):

    static, database = mock_knowledge

    database.return_value = (
        "Lectie: Fonetica limbii române."
    )

    completion = get_completion_mock(mock_groq)

    completion.return_value = make_json_response(
        valid_response
    )

    llm_client.generate_response(
        "Ce este un diftong?"
    )

    system_message = (
        completion.call_args.kwargs["messages"][0]["content"]
    )

    assert "Lectie: Fonetica limbii române." in system_message


def test_both_knowledge_sources_are_included(
    llm_client,
    mock_groq,
    mock_knowledge,
    valid_response
):

    static, database = mock_knowledge

    static.return_value = "INFORMATIE_STATICA"
    database.return_value = "INFORMATIE_DATABASE"

    completion = get_completion_mock(mock_groq)

    completion.return_value = make_json_response(
        valid_response
    )

    llm_client.generate_response(
        "Ce este un diftong?"
    )

    system_message = (
        completion.call_args.kwargs["messages"][0]["content"]
    )

    assert "INFORMATIE_STATICA" in system_message
    assert "INFORMATIE_DATABASE" in system_message

    assert system_message.index(
        "INFORMATIE_STATICA"
    ) < system_message.index(
        "INFORMATIE_DATABASE"
    )


def test_empty_knowledge_keeps_original_prompt(
    llm_client,
    mock_groq,
    valid_response
):

    completion = get_completion_mock(mock_groq)

    completion.return_value = make_json_response(
        valid_response
    )

    llm_client.generate_response(
        "Întrebare fără context"
    )

    messages = completion.call_args.kwargs["messages"]

    assert messages[0]["content"] == SYSTEM_PROMPT


def test_retrieval_uses_current_message(
    llm_client,
    mock_groq,
    mock_knowledge,
    valid_response
):

    completion = get_completion_mock(mock_groq)

    completion.return_value = make_json_response(
        valid_response
    )

    llm_client.generate_response(
        "Ce este un diftong?"
    )

    static, database = mock_knowledge

    static.assert_called_once()
    database.assert_called_once()

    assert "Ce este un diftong?" in (
        static.call_args.args[0]
    )

    assert "Ce este un diftong?" in (
        database.call_args.args[0]
    )


# Conversation context

def test_history_is_sent_to_model(
    llm_client,
    mock_groq,
    isolated_context,
    valid_response
):

    isolated_context.add_message(
        "session-1",
        "user",
        "Ce este un diftong?"
    )

    isolated_context.add_message(
        "session-1",
        "assistant",
        "O vocală și o semivocală."
    )

    completion = get_completion_mock(mock_groq)

    completion.return_value = make_json_response(
        valid_response
    )

    llm_client.generate_response(
        "Îmi mai dai un exemplu?",
        session_id="session-1"
    )

    messages = completion.call_args.kwargs["messages"]

    assert messages[1] == {
        "role": "user",
        "content": "Ce este un diftong?"
    }

    assert messages[2] == {
        "role": "assistant",
        "content": "O vocală și o semivocală."
    }

    assert messages[3] == {
        "role": "user",
        "content": "Îmi mai dai un exemplu?"
    }


def test_retrieval_uses_previous_user_messages(
    llm_client,
    mock_groq,
    mock_knowledge,
    isolated_context,
    valid_response
):

    isolated_context.add_message(
        "session-1",
        "user",
        "Ce este un diftong?"
    )

    isolated_context.add_message(
        "session-1",
        "assistant",
        "EXPLICATIE_TEST"
    )

    completion = get_completion_mock(mock_groq)

    completion.return_value = make_json_response(
        valid_response
    )

    llm_client.generate_response(
        "Îmi mai dai un exemplu?",
        session_id="session-1"
    )

    static, database = mock_knowledge

    for retrieval in (static, database):

        query = retrieval.call_args.args[0]

        assert "Ce este un diftong?" in query

        assert "Îmi mai dai un exemplu?" in query

        assert "EXPLICATIE_TEST" not in query


def test_valid_response_is_saved_to_history(
    llm_client,
    mock_groq,
    isolated_context,
    valid_response
):

    completion = get_completion_mock(mock_groq)

    completion.return_value = make_json_response(
        valid_response
    )

    llm_client.generate_response(
        "Ce este un diftong?",
        session_id="session-1"
    )

    history = isolated_context.get_history(
        "session-1"
    )

    assert len(history) == 2

    assert history[0] == {
        "role": "user",
        "content": "Ce este un diftong?"
    }

    assert history[1]["role"] == "assistant"

    assert json.loads(
        history[1]["content"]
    ) == valid_response


def test_no_session_does_not_save_history(
    llm_client,
    mock_groq,
    isolated_context,
    valid_response
):

    completion = get_completion_mock(mock_groq)

    completion.return_value = make_json_response(
        valid_response
    )

    llm_client.generate_response(
        "Ce este un diftong?"
    )

    assert isolated_context.conversations == {}


def test_other_session_history_is_not_included(
    llm_client,
    mock_groq,
    isolated_context,
    valid_response
):

    isolated_context.add_message(
        "session-1",
        "user",
        "MESAJ_DIN_ALTA_SESIUNE"
    )

    completion = get_completion_mock(mock_groq)

    completion.return_value = make_json_response(
        valid_response
    )

    llm_client.generate_response(
        "Ce este un diftong?",
        session_id="session-2"
    )

    messages = completion.call_args.kwargs["messages"]

    assert all(
        "MESAJ_DIN_ALTA_SESIUNE" not in message["content"]
        for message in messages
    )


# Invalid responses and retry

@pytest.mark.parametrize(
    "invalid_content",
    [
        None,
        "",
        "Acesta nu este JSON",
        "{invalid-json}",
        "{}",
        "[]",
        '{"reply": "Răspuns incomplet"}',
    ]
)
def test_invalid_response_triggers_retry(
    llm_client,
    mock_groq,
    valid_response,
    invalid_content
):

    completion = get_completion_mock(mock_groq)

    completion.side_effect = [
        make_raw_response(invalid_content),
        make_json_response(valid_response)
    ]

    result = llm_client.generate_response(
        "Ce este un diftong?"
    )

    assert result == valid_response

    assert completion.call_count == 2


def test_long_response_triggers_retry(
    llm_client,
    mock_groq,
    valid_response
):

    invalid_response = {
        **valid_response,
        "reply": " ".join(["cuvânt"] * 101)
    }

    completion = get_completion_mock(mock_groq)

    completion.side_effect = [
        make_json_response(invalid_response),
        make_json_response(valid_response)
    ]

    result = llm_client.generate_response(
        "Ce este un diftong?"
    )

    assert result == valid_response

    assert completion.call_count == 2


def test_retry_includes_additional_instructions(
    llm_client,
    mock_groq,
    valid_response
):

    completion = get_completion_mock(mock_groq)

    completion.side_effect = [
        make_raw_response("invalid JSON"),
        make_json_response(valid_response)
    ]

    llm_client.generate_response(
        "Ce este un diftong?"
    )

    first_call = completion.call_args_list[0]
    second_call = completion.call_args_list[1]

    first_prompt = (
        first_call.kwargs["messages"][0]["content"]
    )

    second_prompt = (
        second_call.kwargs["messages"][0]["content"]
    )

    assert second_prompt.startswith(first_prompt)

    assert "Returnează un obiect JSON" in second_prompt

    assert len(second_prompt) > len(first_prompt)


def test_retry_saves_only_valid_response(
    llm_client,
    mock_groq,
    isolated_context,
    valid_response
):

    completion = get_completion_mock(mock_groq)

    completion.side_effect = [
        make_raw_response("invalid JSON"),
        make_json_response(valid_response)
    ]

    llm_client.generate_response(
        "Ce este un diftong?",
        session_id="session-1"
    )

    history = isolated_context.get_history(
        "session-1"
    )

    assert len(history) == 2

    assert json.loads(
        history[-1]["content"]
    ) == valid_response


# Fallback

def test_repeated_invalid_responses_return_fallback(
    llm_client,
    mock_groq
):

    completion = get_completion_mock(mock_groq)

    completion.return_value = make_raw_response(
        "invalid JSON"
    )

    result = llm_client.generate_response(
        "Ce este un diftong?"
    )

    assert result == LLMClient.fallback_response()

    assert completion.call_count == 2


def test_failed_generation_does_not_save_history(
    llm_client,
    mock_groq,
    isolated_context
):

    completion = get_completion_mock(mock_groq)

    completion.return_value = make_raw_response(
        "invalid JSON"
    )

    llm_client.generate_response(
        "Ce este un diftong?",
        session_id="session-1"
    )

    assert isolated_context.get_history(
        "session-1"
    ) == []


def test_fallback_has_valid_structure():

    fallback = LLMClient.fallback_response()

    assert Guardrails.validate_output(
        fallback
    ) == fallback


# API errors

def test_rate_limit_returns_fallback(
    llm_client,
    mock_groq
):

    request = httpx.Request(
        "POST",
        "https://example.test"
    )

    response = httpx.Response(
        429,
        request=request
    )

    completion = get_completion_mock(mock_groq)

    completion.side_effect = RateLimitError(
        "Rate limit exceeded",
        response=response,
        body=None
    )

    result = llm_client.generate_response(
        "Ce este un diftong?"
    )

    assert result == LLMClient.fallback_response()

    completion.assert_called_once()


def test_connection_error_returns_fallback(
    llm_client,
    mock_groq
):

    request = httpx.Request(
        "POST",
        "https://example.test"
    )

    completion = get_completion_mock(mock_groq)

    completion.side_effect = APIConnectionError(
        request=request
    )

    result = llm_client.generate_response(
        "Ce este un diftong?"
    )

    assert result == LLMClient.fallback_response()

    completion.assert_called_once()


def test_timeout_returns_fallback(
    llm_client,
    mock_groq
):

    request = httpx.Request(
        "POST",
        "https://example.test"
    )

    completion = get_completion_mock(mock_groq)

    completion.side_effect = APITimeoutError(
        request=request
    )

    result = llm_client.generate_response(
        "Ce este un diftong?"
    )

    assert result == LLMClient.fallback_response()

    completion.assert_called_once()


def test_api_error_does_not_save_history(
    llm_client,
    mock_groq,
    isolated_context
):

    request = httpx.Request(
        "POST",
        "https://example.test"
    )

    completion = get_completion_mock(mock_groq)

    completion.side_effect = APIConnectionError(
        request=request
    )

    llm_client.generate_response(
        "Ce este un diftong?",
        session_id="session-1"
    )

    assert isolated_context.get_history(
        "session-1"
    ) == []


# Output guardrail integration

def test_extra_guiding_questions_are_removed(
    llm_client,
    mock_groq,
    valid_response
):

    response = {
        **valid_response,
        "guiding_questions": [
            "Prima întrebare?",
            "A doua întrebare?",
            "A treia întrebare?"
        ]
    }

    completion = get_completion_mock(mock_groq)

    completion.return_value = make_json_response(
        response
    )

    result = llm_client.generate_response(
        "Ce este un diftong?"
    )

    assert len(result["guiding_questions"]) == 2

    completion.assert_called_once()


def test_unexpected_output_fields_are_removed(
    llm_client,
    mock_groq,
    valid_response
):

    response = {
        **valid_response,
        "extra_field": "Extra information"
    }

    completion = get_completion_mock(mock_groq)

    completion.return_value = make_json_response(
        response
    )

    result = llm_client.generate_response(
        "Ce este un diftong?"
    )

    assert "extra_field" not in result

    assert result == valid_response