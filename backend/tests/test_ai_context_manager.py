from concurrent.futures import ThreadPoolExecutor

import pytest

from app.services.ai.context_manager import ContextManager


@pytest.fixture
def manager():
    return ContextManager()


# Initialization tests

def test_manager_initialization(manager):

    assert manager.conversations == {}
    assert manager.MAX_MESSAGES == 10


def test_new_session_has_empty_history(manager):

    assert manager.get_history("session-1") == []


def test_reading_unknown_session_does_not_create_it(manager):

    manager.get_history("unknown-session")

    assert "unknown-session" not in manager.conversations


# Adding messages

def test_add_user_message(manager):

    manager.add_message(
        "session-1",
        "user",
        "Ce este un diftong?"
    )

    assert manager.get_history("session-1") == [
        {
            "role": "user",
            "content": "Ce este un diftong?"
        }
    ]


def test_add_assistant_message(manager):

    manager.add_message(
        "session-1",
        "assistant",
        "Diftongul conține o vocală și o semivocală."
    )

    assert manager.get_history("session-1") == [
        {
            "role": "assistant",
            "content": (
                "Diftongul conține o vocală "
                "și o semivocală."
            )
        }
    ]


def test_conversation_preserves_message_order(manager):

    messages = [
        ("user", "Ce este un diftong?"),
        ("assistant", "O vocală și o semivocală."),
        ("user", "Îmi poți da un exemplu?"),
        ("assistant", "Cuvântul «soare».")
    ]

    for role, content in messages:

        manager.add_message(
            "session-1",
            role,
            content
        )

    expected = [
        {
            "role": role,
            "content": content
        }
        for role, content in messages
    ]

    assert manager.get_history("session-1") == expected


# Session isolation

def test_sessions_are_independent(manager):

    manager.add_message(
        "session-1",
        "user",
        "Ce este un diftong?"
    )

    manager.add_message(
        "session-2",
        "user",
        "Ce este o metaforă?"
    )

    history1 = manager.get_history("session-1")
    history2 = manager.get_history("session-2")

    assert history1[0]["content"] == "Ce este un diftong?"
    assert history2[0]["content"] == "Ce este o metaforă?"


def test_unknown_session_cannot_access_other_history(manager):

    manager.add_message(
        "session-1",
        "user",
        "Mesaj de test"
    )

    assert manager.get_history("session-2") == []


def test_manager_instances_are_independent():

    first_manager = ContextManager()
    second_manager = ContextManager()

    first_manager.add_message(
        "session-1",
        "user",
        "Mesaj de test"
    )

    assert second_manager.get_history("session-1") == []


# Message limit

@pytest.mark.parametrize(
    "message_count, expected_count",
    [
        (0, 0),
        (1, 1),
        (5, 5),
        (9, 9),
        (10, 10),
        (11, 10),
        (20, 10),
        (100, 10)
    ]
)
def test_history_message_limit(
    manager,
    message_count,
    expected_count
):

    for index in range(message_count):

        manager.add_message(
            "session-1",
            "user",
            f"Mesaj {index}"
        )

    history = manager.get_history("session-1")

    assert len(history) == expected_count


def test_oldest_messages_are_removed(manager):

    for index in range(15):

        manager.add_message(
            "session-1",
            "user",
            f"Mesaj {index}"
        )

    history = manager.get_history("session-1")

    assert history[0]["content"] == "Mesaj 5"
    assert history[-1]["content"] == "Mesaj 14"


def test_latest_messages_preserve_order(manager):

    for index in range(25):

        manager.add_message(
            "session-1",
            "user",
            f"Mesaj {index}"
        )

    history = manager.get_history("session-1")

    expected = [
        f"Mesaj {index}"
        for index in range(15, 25)
    ]

    assert [
        message["content"]
        for message in history
    ] == expected


def test_message_limit_is_applied_per_session(manager):

    for index in range(20):

        manager.add_message(
            "session-1",
            "user",
            f"Mesaj {index}"
        )

    manager.add_message(
        "session-2",
        "user",
        "Mesaj separat"
    )

    assert len(manager.get_history("session-1")) == 10
    assert len(manager.get_history("session-2")) == 1


def test_limit_counts_both_user_and_assistant_messages(manager):

    for index in range(6):

        manager.add_message(
            "session-1",
            "user",
            f"Întrebare {index}"
        )

        manager.add_message(
            "session-1",
            "assistant",
            f"Răspuns {index}"
        )

    history = manager.get_history("session-1")

    assert len(history) == 10

    assert history[0]["content"] == "Întrebare 1"
    assert history[-1]["content"] == "Răspuns 5"


# History copy protection

def test_returned_history_is_independent(manager):

    manager.add_message(
        "session-1",
        "user",
        "Mesaj original"
    )

    history = manager.get_history("session-1")

    history.append({
        "role": "user",
        "content": "Mesaj adăugat din exterior"
    })

    assert len(manager.get_history("session-1")) == 1


def test_returned_messages_are_copies(manager):

    manager.add_message(
        "session-1",
        "user",
        "Mesaj original"
    )

    history = manager.get_history("session-1")

    history[0]["content"] = "Mesaj modificat"

    assert manager.get_history("session-1")[0]["content"] == (
        "Mesaj original"
    )


def test_clearing_returned_list_does_not_clear_history(manager):

    manager.add_message(
        "session-1",
        "user",
        "Mesaj original"
    )

    history = manager.get_history("session-1")

    history.clear()

    assert len(manager.get_history("session-1")) == 1


def test_history_is_a_snapshot(manager):

    manager.add_message(
        "session-1",
        "user",
        "Primul mesaj"
    )

    old_history = manager.get_history("session-1")

    manager.add_message(
        "session-1",
        "assistant",
        "Al doilea mesaj"
    )

    assert len(old_history) == 1
    assert len(manager.get_history("session-1")) == 2


# Clearing conversation history

def test_clear_existing_history(manager):

    manager.add_message(
        "session-1",
        "user",
        "Mesaj de test"
    )

    manager.clear_history("session-1")

    assert manager.get_history("session-1") == []
    assert "session-1" not in manager.conversations


def test_clear_unknown_session(manager):

    manager.clear_history("unknown-session")

    assert manager.conversations == {}


def test_clear_history_twice(manager):

    manager.add_message(
        "session-1",
        "user",
        "Mesaj de test"
    )

    manager.clear_history("session-1")
    manager.clear_history("session-1")

    assert manager.get_history("session-1") == []


def test_clear_history_does_not_affect_other_sessions(manager):

    manager.add_message(
        "session-1",
        "user",
        "Primul elev"
    )

    manager.add_message(
        "session-2",
        "user",
        "Al doilea elev"
    )

    manager.clear_history("session-1")

    assert manager.get_history("session-1") == []

    assert len(manager.get_history("session-2")) == 1


def test_session_can_restart_after_clearing(manager):

    manager.add_message(
        "session-1",
        "user",
        "Mesaj vechi"
    )

    manager.clear_history("session-1")

    manager.add_message(
        "session-1",
        "user",
        "Mesaj nou"
    )

    assert manager.get_history("session-1") == [
        {
            "role": "user",
            "content": "Mesaj nou"
        }
    ]


# Unicode support

@pytest.mark.parametrize(
    "message",
    [
        "Învățare și înțelegere",
        "Știință, țară, română",
        "Ce înseamnă metaforă?",
        "DIFTONG ȘI HIAT",
    ]
)
def test_romanian_characters_are_preserved(manager, message):

    manager.add_message(
        "session-1",
        "user",
        message
    )

    assert manager.get_history("session-1")[0]["content"] == (
        message
    )


# Concurrent access

def test_concurrent_messages_without_truncation(manager):

    def add_message(index):

        manager.add_message(
            "session-1",
            "user",
            f"Mesaj {index}"
        )

    with ThreadPoolExecutor(max_workers=5) as executor:

        list(executor.map(add_message, range(10)))

    history = manager.get_history("session-1")

    assert len(history) == 10

    assert {
        message["content"]
        for message in history
    } == {
        f"Mesaj {index}"
        for index in range(10)
    }


def test_concurrent_messages_respect_history_limit(manager):

    def add_message(index):

        manager.add_message(
            "session-1",
            "user",
            f"Mesaj {index}"
        )

    with ThreadPoolExecutor(max_workers=10) as executor:

        list(executor.map(add_message, range(100)))

    history = manager.get_history("session-1")

    assert len(history) == 10

    assert len({
        message["content"]
        for message in history
    }) == 10

    assert all(
        message["role"] == "user"
        for message in history
    )


def test_concurrent_sessions_are_isolated(manager):

    def populate_session(session_index):

        session_id = f"session-{session_index}"

        for index in range(10):

            manager.add_message(
                session_id,
                "user",
                f"Elev {session_index}, mesaj {index}"
            )

    with ThreadPoolExecutor(max_workers=10) as executor:

        list(executor.map(populate_session, range(20)))

    assert len(manager.conversations) == 20

    for session_index in range(20):

        history = manager.get_history(
            f"session-{session_index}"
        )

        assert len(history) == 10

        assert all(
            message["content"].startswith(
                f"Elev {session_index},"
            )
            for message in history
        )


def test_concurrent_reading_and_writing(manager):

    def add_message(index):

        manager.add_message(
            "session-1",
            "user",
            f"Mesaj {index}"
        )

        history = manager.get_history("session-1")

        assert len(history) <= 10

        assert all(
            "role" in message and "content" in message
            for message in history
        )

    with ThreadPoolExecutor(max_workers=10) as executor:

        list(executor.map(add_message, range(100)))

    assert len(manager.get_history("session-1")) == 10