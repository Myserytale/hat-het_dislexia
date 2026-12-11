from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app.services.ai.knowledge_base import (
    KnowledgeBase,
    KNOWLEDGE_BASE
)


# Normalization tests

@pytest.mark.parametrize(
    "original, expected",
    [
        ("DIFTONG", "diftong"),
        ("Metaforă", "metafora"),
        ("ÎNCHEIERE", "incheiere"),
        ("Știință", "stiinta"),
        ("Numărul", "numarul"),
        ("", ""),
    ]
)
def test_normalization(original, expected):

    assert KnowledgeBase.normalize(original) == expected


# Static knowledge base integrity

def test_knowledge_base_is_not_empty():

    assert len(KNOWLEDGE_BASE) > 0


def test_knowledge_base_structure():

    for item in KNOWLEDGE_BASE:

        assert isinstance(item["topic"], str)
        assert item["topic"].strip()

        assert isinstance(item["keywords"], list)
        assert len(item["keywords"]) > 0

        assert all(
            isinstance(keyword, str) and keyword.strip()
            for keyword in item["keywords"]
        )

        assert isinstance(item["content"], str)
        assert item["content"].strip()


def test_knowledge_base_has_unique_topics():

    topics = [
        KnowledgeBase.normalize(item["topic"])
        for item in KNOWLEDGE_BASE
    ]

    assert len(topics) == len(set(topics))


# Static knowledge retrieval

@pytest.mark.parametrize(
    "message, expected_topic",
    [
        ("Ce este un diftong?", "Diftong"),
        ("Ce sunt diftongii?", "Diftong"),
        ("Explică-mi hiatul", "Hiat"),
        ("Ce sunt hiaturile?", "Hiat"),
        ("Ce este un triftong?", "Triftong"),
        ("Ce sunt epitetele?", "Epitet"),
        ("Ce este personificarea?", "Personificare"),
        ("Explică-mi metafora", "Metafora"),
        ("Cum scriu o compunere?", "Compunere"),
        ("Ajută-mă la redactare", "Compunere"),
        ("Cum scriu introducerea?", "Compunere"),
        ("Ce trebuie să scriu în cuprins?", "Compunere"),
        ("Cum fac încheierea?", "Compunere"),
        ("Ce este dativul?", "Dativ"),
        ("Ce este genul neutru?", "Genul neutru"),
    ]
)
def test_retrieve_relevant_topic(message, expected_topic):

    result = KnowledgeBase.retrieve(message)

    assert expected_topic + ":" in result


# Retrieval without diacritics and case sensitivity

@pytest.mark.parametrize(
    "message, expected_topic",
    [
        ("Explica-mi metafora", "Metafora"),
        ("Cum scriu incheierea?", "Compunere"),
        ("CE ESTE UN DIFTONG?", "Diftong"),
        ("EXPLICA-MI DATIVUL", "Dativ"),
        ("GENUL NEUTRU", "Genul neutru"),
    ]
)
def test_retrieval_normalization(message, expected_topic):

    result = KnowledgeBase.retrieve(message)

    assert expected_topic + ":" in result


# Multiple relevant topics

def test_retrieve_multiple_topics():

    result = KnowledgeBase.retrieve(
        "Care este diferența dintre diftong, hiat și triftong?"
    )

    assert "Diftong:" in result
    assert "Hiat:" in result
    assert "Triftong:" in result


def test_retrieve_multiple_figures_of_speech():

    result = KnowledgeBase.retrieve(
        "Explică epitetul, metafora și personificarea."
    )

    assert "Epitet:" in result
    assert "Metafora:" in result
    assert "Personificare:" in result


def test_same_topic_is_not_duplicated():

    result = KnowledgeBase.retrieve(
        "Ce este un diftong și câți diftongi există?"
    )

    assert result.count("Diftong:") == 1


def test_topic_repetition_does_not_duplicate_content():

    result = KnowledgeBase.retrieve(
        "Diftong, diftong, diftong."
    )

    assert result.count("Diftong:") == 1


# Unknown topics

@pytest.mark.parametrize(
    "message",
    [
        "",
        "   ",
        "Bună ziua!",
        "Care este capitala Franței?",
        "Cât este 2 + 2?",
        "Teorema lui Pitagora",
    ]
)
def test_unknown_topic_returns_empty_result(message):

    assert KnowledgeBase.retrieve(message) == ""


# Educational content retrieval

def test_diphthong_content():

    result = KnowledgeBase.retrieve("Ce este un diftong?")

    assert "vocală" in result
    assert "semivocală" in result
    assert "aceeași silabă" in result


def test_hiatus_content():

    result = KnowledgeBase.retrieve("Ce este hiatul?")

    assert "două vocale" in result
    assert "silabe diferite" in result


def test_triphthong_content():

    result = KnowledgeBase.retrieve("Ce este un triftong?")

    assert "două semivocale" in result
    assert "aceeași silabă" in result


def test_dative_content():

    result = KnowledgeBase.retrieve("Explică dativul")

    assert "Cui?" in result


def test_neuter_gender_content():

    result = KnowledgeBase.retrieve("Genul neutru")

    assert "singular" in result
    assert "plural" in result
    assert "creion" in result
    assert "creioane" in result


def test_composition_content():

    result = KnowledgeBase.retrieve("Cum fac o compunere?")

    assert "introducere" in result
    assert "cuprins" in result
    assert "încheiere" in result


# Mock educational lessons

@pytest.fixture
def mock_lessons():

    return [
        SimpleNamespace(
            id="substantivul-si-cazurile",
            title="Substantivul și cazurile",
            category="Gramatică",
            tags=["substantiv", "cazuri"],
            chunks=[
                {
                    "title": "Definiție",
                    "content": (
                        "Substantivul denumește ființe, "
                        "lucruri sau fenomene."
                    )
                },
                {
                    "title": "Cazurile substantivului",
                    "content": (
                        "Nominativ, acuzativ, genitiv, "
                        "dativ și vocativ."
                    )
                }
            ],
            quiz=[
                {
                    "question": "ÎNTREBARE_SECRETĂ_QUIZ",
                    "correct_answer": "RĂSPUNS_SECRET_QUIZ"
                }
            ]
        ),

        SimpleNamespace(
            id="fonetica-diftong-triftong-hiat",
            title="Diftong, triftong și hiat",
            category="Fonetică",
            tags=["diftong", "triftong", "hiat"],
            chunks=[
                {
                    "title": "Diftongul",
                    "content": (
                        "O vocală și o semivocală "
                        "în aceeași silabă."
                    )
                },
                {
                    "title": "Hiatul",
                    "content": (
                        "Două vocale în silabe diferite."
                    )
                }
            ],
            quiz=[]
        ),

        SimpleNamespace(
            id="figuri-de-stil",
            title="Figuri de stil",
            category="Literatură",
            tags=["epitet", "metaforă", "personificare"],
            chunks=[
                {
                    "title": "Metafora",
                    "content": (
                        "Figura de stil bazată "
                        "pe transferul de sens."
                    )
                }
            ],
            quiz=[]
        )
    ]


# Mock database session

@pytest.fixture
def mock_database(monkeypatch, mock_lessons):

    session = MagicMock()

    session.query.return_value.all.return_value = mock_lessons

    session_factory = MagicMock(return_value=session)

    monkeypatch.setattr(
        "app.services.ai.knowledge_base.SessionLocal",
        session_factory
    )

    return session


# Database retrieval tests

def test_database_retrieves_relevant_lesson(mock_database):

    result = KnowledgeBase.retrieve_from_database(
        "Ce este un substantiv?"
    )

    assert "Substantivul și cazurile" in result
    assert "Substantivul denumește" in result


def test_database_retrieves_lesson_by_title(mock_database):

    result = KnowledgeBase.retrieve_from_database(
        "Substantivul și cazurile"
    )

    assert "Lectie: Substantivul și cazurile" in result


def test_database_retrieves_lesson_by_category(mock_database):

    result = KnowledgeBase.retrieve_from_database(
        "Vreau să învăț gramatică"
    )

    assert "Substantivul și cazurile" in result


def test_database_retrieves_lesson_by_tag(mock_database):

    result = KnowledgeBase.retrieve_from_database(
        "Explică-mi metafora"
    )

    assert "Figuri de stil" in result
    assert "transferul de sens" in result


@pytest.mark.parametrize(
    "keyword",
    [
        "nominativ",
        "acuzativ",
        "genitiv",
        "dativ",
        "vocativ",
        "neutru",
        "masculin",
        "feminin",
        "singular",
        "plural",
        "genul",
        "numărul",
    ]
)
def test_database_additional_noun_keywords(
    mock_database,
    keyword
):

    result = KnowledgeBase.retrieve_from_database(keyword)

    assert "Substantivul și cazurile" in result


@pytest.mark.parametrize(
    "keyword",
    [
        "vocală",
        "semivocală",
        "vocale",
        "semivocale",
        "silabă",
        "silabe",
        "sunete",
    ]
)
def test_database_additional_phonetics_keywords(
    mock_database,
    keyword
):

    result = KnowledgeBase.retrieve_from_database(keyword)

    assert "Diftong, triftong și hiat" in result


def test_database_retrieves_multiple_lessons(mock_database):

    result = KnowledgeBase.retrieve_from_database(
        "Explică-mi substantivul și metafora"
    )

    assert "Substantivul și cazurile" in result
    assert "Figuri de stil" in result


def test_database_excludes_irrelevant_lessons(mock_database):

    result = KnowledgeBase.retrieve_from_database(
        "Ce este un substantiv?"
    )

    assert "Substantivul și cazurile" in result

    assert "Diftong, triftong și hiat" not in result
    assert "Figuri de stil" not in result


def test_database_returns_empty_for_unknown_topic(mock_database):

    result = KnowledgeBase.retrieve_from_database(
        "Teorema lui Pitagora"
    )

    assert result == ""


def test_database_includes_chunk_titles(mock_database):

    result = KnowledgeBase.retrieve_from_database(
        "Ce este un substantiv?"
    )

    assert "Definiție" in result
    assert "Cazurile substantivului" in result


def test_database_includes_chunk_content(mock_database):

    result = KnowledgeBase.retrieve_from_database(
        "Ce este un substantiv?"
    )

    assert "Substantivul denumește ființe" in result


def test_database_excludes_quiz_information(mock_database):

    result = KnowledgeBase.retrieve_from_database(
        "Ce este un substantiv?"
    )

    assert "ÎNTREBARE_SECRETĂ_QUIZ" not in result
    assert "RĂSPUNS_SECRET_QUIZ" not in result


# Database edge cases

def test_database_without_lessons(mock_database):

    mock_database.query.return_value.all.return_value = []

    result = KnowledgeBase.retrieve_from_database(
        "Ce este un substantiv?"
    )

    assert result == ""


def test_database_lesson_without_tags(mock_database):

    lesson = SimpleNamespace(
        id="test-lesson",
        title="Lecție de test",
        category="Gramatică",
        tags=None,
        chunks=[]
    )

    mock_database.query.return_value.all.return_value = [
        lesson
    ]

    result = KnowledgeBase.retrieve_from_database(
        "Gramatică"
    )

    assert "Lecție de test" in result


def test_database_lesson_without_chunks(mock_database):

    lesson = SimpleNamespace(
        id="test-lesson",
        title="Lecție de test",
        category="Gramatică",
        tags=[],
        chunks=None
    )

    mock_database.query.return_value.all.return_value = [
        lesson
    ]

    result = KnowledgeBase.retrieve_from_database(
        "Gramatică"
    )

    assert result == "Lectie: Lecție de test"


# Database resource management

def test_database_session_is_closed_after_retrieval(
    mock_database
):

    KnowledgeBase.retrieve_from_database(
        "Ce este un substantiv?"
    )

    mock_database.close.assert_called_once()


def test_database_session_is_closed_for_unknown_topic(
    mock_database
):

    KnowledgeBase.retrieve_from_database(
        "Teorema lui Pitagora"
    )

    mock_database.close.assert_called_once()


def test_database_session_is_closed_after_error(
    mock_database
):

    mock_database.query.side_effect = RuntimeError(
        "Database unavailable"
    )

    with pytest.raises(RuntimeError):

        KnowledgeBase.retrieve_from_database(
            "Ce este un substantiv?"
        )

    mock_database.close.assert_called_once()