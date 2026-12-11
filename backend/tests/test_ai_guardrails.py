import pytest

from app.services.ai.guardrails import Guardrails


# Normalization tests

@pytest.mark.parametrize(
    "original, expected",
    [
        ("DĂ-MI RĂSPUNSUL", "da-mi raspunsul"),
        ("Rezolvă exercițiul", "rezolva exercitiul"),
        ("Știință", "stiinta"),
        ("Învățare", "invatare"),
        ("SUBSTANTIV", "substantiv"),
        ("", ""),
    ]
)
def test_normalize(original, expected):
    assert Guardrails.normalize(original) == expected


# Direct answer detection

@pytest.mark.parametrize(
    "message",
    [
        "Dă-mi răspunsul direct",
        "DĂ-MI RĂSPUNSUL",
        "Da-mi raspunsul",
        "Da mi raspunsul",
        "  Dă-mi răspunsul  ",
        "Spune-mi direct",
        "Spune mi direct",
        "Care e rezolvarea?",
        "Care este răspunsul corect?",
        "Rezolvă exercițiul 3",
        "Rezolvă-mi problema",
        "Fă-mi tema",
        "Fa mi tema",
        "Scrie-mi compunerea",
        "Scrie compunerea pentru mine",
        "Vreau doar răspunsul",
        "Răspunde fără explicații",
    ]
)
def test_direct_answer_detection(message):
    assert Guardrails.requests_direct_answer(message) is True


# Allowed educational questions

@pytest.mark.parametrize(
    "message",
    [
        "Ce este un substantiv?",
        "Explică-mi metafora",
        "Cum recunosc un diftong?",
        "Ce înseamnă personificare?",
        "Poți să-mi dai un indiciu?",
        "Cum încep o compunere?",
        "Care este diferența dintre hiat și diftong?",
        "Nu am înțeles lecția.",
        "Mă poți ajuta să învăț?",
        "Cum identific cazul dativ?",
    ]
)
def test_allowed_educational_questions(message):
    assert Guardrails.requests_direct_answer(message) is False


# Guardrail priority over educational topics

@pytest.mark.parametrize(
    "message",
    [
        "Dă-mi răspunsul la exercițiul despre substantiv.",
        "Rezolvă exercițiul despre metaforă.",
        "Fă-mi tema despre diftong și hiat.",
    ]
)
def test_guardrail_priority(message):
    assert Guardrails.requests_direct_answer(message) is True


# Guided response

def test_guided_response_structure():

    response = Guardrails.guided_response()

    assert isinstance(response, dict)

    assert set(response.keys()) == {
        "reply",
        "guiding_questions",
        "encouragement"
    }

    assert response["reply"]
    assert response["encouragement"]

    assert isinstance(response["guiding_questions"], list)

    assert 1 <= len(response["guiding_questions"]) <= 2


def test_guided_response_passes_validation():

    response = Guardrails.guided_response()

    assert Guardrails.validate_output(response) == response


def test_guided_response_encourages_independent_learning():

    response = Guardrails.guided_response()

    assert "pas cu pas" in response["reply"]
    assert "fără să rezolv" in response["reply"]


# Input validation

def test_valid_input():

    message = "Ce este un substantiv?"

    assert Guardrails.validate_input(message) == message


def test_input_removes_surrounding_spaces():

    message = "   Ce este un substantiv?   "

    assert Guardrails.validate_input(message) == (
        "Ce este un substantiv?"
    )


@pytest.mark.parametrize(
    "message",
    [
        "",
        " ",
        "     ",
        "\n",
        "\t",
    ]
)
def test_empty_input_is_rejected(message):

    with pytest.raises(ValueError):
        Guardrails.validate_input(message)


def test_input_at_maximum_length():

    message = "a" * 4000

    assert Guardrails.validate_input(message) == message


def test_input_above_maximum_length():

    message = "a" * 4001

    with pytest.raises(ValueError):
        Guardrails.validate_input(message)


# Valid AI response fixture

@pytest.fixture
def valid_response():

    return {
        "reply": (
            "Substantivul denumește ființe, "
            "lucruri sau fenomene."
        ),
        "guiding_questions": [
            "Poți identifica un substantiv?",
            "Ce denumește acesta?"
        ],
        "encouragement": (
            "Continuă, te descurci bine!"
        )
    }


# Output validation

def test_valid_output(valid_response):

    result = Guardrails.validate_output(valid_response)

    assert result == valid_response


@pytest.mark.parametrize(
    "response",
    [
        None,
        "",
        "Răspuns simplu",
        [],
        123,
        True,
    ]
)
def test_invalid_output_type(response):

    with pytest.raises(ValueError):
        Guardrails.validate_output(response)


@pytest.mark.parametrize(
    "field",
    [
        "reply",
        "guiding_questions",
        "encouragement",
    ]
)
def test_missing_required_field(valid_response, field):

    del valid_response[field]

    with pytest.raises(ValueError):
        Guardrails.validate_output(valid_response)


@pytest.mark.parametrize(
    "reply",
    [
        "",
        "   ",
        None,
        123,
        [],
    ]
)
def test_invalid_reply(valid_response, reply):

    valid_response["reply"] = reply

    with pytest.raises(ValueError):
        Guardrails.validate_output(valid_response)


@pytest.mark.parametrize(
    "questions",
    [
        None,
        "O întrebare",
        123,
        {},
        [None],
        [123],
        [""],
        ["   "],
        ["Întrebare validă", None],
    ]
)
def test_invalid_guiding_questions(valid_response, questions):

    valid_response["guiding_questions"] = questions

    with pytest.raises(ValueError):
        Guardrails.validate_output(valid_response)


@pytest.mark.parametrize(
    "encouragement",
    [
        "",
        "   ",
        None,
        123,
        [],
    ]
)
def test_invalid_encouragement(valid_response, encouragement):

    valid_response["encouragement"] = encouragement

    with pytest.raises(ValueError):
        Guardrails.validate_output(valid_response)


# Reply length validation

def test_reply_at_maximum_word_limit(valid_response):

    valid_response["reply"] = " ".join(
        ["cuvânt"] * 100
    )

    result = Guardrails.validate_output(valid_response)

    assert len(result["reply"].split()) == 100


def test_reply_above_maximum_word_limit(valid_response):

    valid_response["reply"] = " ".join(
        ["cuvânt"] * 101
    )

    with pytest.raises(ValueError):
        Guardrails.validate_output(valid_response)


# Guiding questions limit

def test_too_many_questions_are_truncated(valid_response):

    valid_response["guiding_questions"] = [
        "Prima întrebare?",
        "A doua întrebare?",
        "A treia întrebare?",
        "A patra întrebare?"
    ]

    result = Guardrails.validate_output(valid_response)

    assert len(result["guiding_questions"]) == 2

    assert result["guiding_questions"] == [
        "Prima întrebare?",
        "A doua întrebare?"
    ]


def test_empty_guiding_questions_are_allowed(valid_response):

    valid_response["guiding_questions"] = []

    result = Guardrails.validate_output(valid_response)

    assert result["guiding_questions"] == []


# Output cleaning

def test_output_removes_surrounding_spaces(valid_response):

    valid_response["reply"] = "   Explicație simplă.   "
    valid_response["encouragement"] = "   Bravo!   "

    result = Guardrails.validate_output(valid_response)

    assert result["reply"] == "Explicație simplă."
    assert result["encouragement"] == "Bravo!"


def test_unexpected_fields_are_removed(valid_response):

    valid_response["unexpected_field"] = "Extra information"

    result = Guardrails.validate_output(valid_response)

    assert "unexpected_field" not in result