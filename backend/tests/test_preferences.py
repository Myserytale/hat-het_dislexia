"""
Teste pentru preferințele de accesibilitate (font, culori pastelate, riglă, TTS, timp suplimentar).
"""
import pytest

from conftest import DEFAULT_PREFERENCES

THEMES = ["pastel-cream", "pastel-mint", "pastel-peach", "pastel-sky", "pastel-dark"]
FONTS = ["OpenDyslexic", "Lexend", "Atkinson", "Sans"]


@pytest.fixture(autouse=True)
def _clean_prefs(reset_preferences):
    yield


def test_default_preferences_match_dyslexia_friendly_values(client):
    prefs = client.get("/api/preferences").json()
    assert prefs == DEFAULT_PREFERENCES
    # valori recomandate pentru dislexie (spațiere generoasă, riglă activă, TTS puțin mai lent)
    assert prefs["line_height"] >= 1.5
    assert prefs["letter_spacing"] > 0
    assert prefs["tts_speed"] < 1.0
    assert prefs["reading_ruler_enabled"] is True


def test_get_preferences_is_idempotent(client):
    assert client.get("/api/preferences").json() == client.get("/api/preferences").json()


@pytest.mark.parametrize("theme", THEMES)
def test_every_theme_can_be_saved_and_loaded(client, theme):
    client.put("/api/preferences", json={**DEFAULT_PREFERENCES, "color_theme": theme})
    assert client.get("/api/preferences").json()["color_theme"] == theme


@pytest.mark.parametrize("font", FONTS)
def test_every_font_can_be_saved_and_loaded(client, font):
    client.put("/api/preferences", json={**DEFAULT_PREFERENCES, "font_family": font})
    assert client.get("/api/preferences").json()["font_family"] == font


@pytest.mark.parametrize(
    "field, value",
    [
        ("font_size", 28),
        ("letter_spacing", 0.15),
        ("line_height", 2.2),
        ("tts_speed", 0.6),
        ("reading_ruler_enabled", False),
        ("syllable_highlight", True),
        ("extra_time_minutes", 30),
    ],
)
def test_each_field_roundtrips_independently(client, field, value):
    body = {**DEFAULT_PREFERENCES, field: value}
    put = client.put("/api/preferences", json=body)
    assert put.status_code == 200 and put.json()[field] == value
    saved = client.get("/api/preferences").json()
    assert saved[field] == value
    # celelalte câmpuri rămân neschimbate
    for other, default in DEFAULT_PREFERENCES.items():
        if other != field:
            assert saved[other] == default


def test_put_returns_exactly_what_was_saved(client):
    body = {**DEFAULT_PREFERENCES, "font_family": "Atkinson", "font_size": 24}
    assert client.put("/api/preferences", json=body).json() == body


def test_last_write_wins(client):
    for size in (16, 20, 24, 30):
        client.put("/api/preferences", json={**DEFAULT_PREFERENCES, "font_size": size})
    assert client.get("/api/preferences").json()["font_size"] == 30


def test_empty_put_body_resets_to_defaults(client):
    client.put("/api/preferences", json={**DEFAULT_PREFERENCES, "font_size": 30})
    res = client.put("/api/preferences", json={})
    assert res.status_code == 200
    assert res.json() == DEFAULT_PREFERENCES


def test_unknown_fields_are_ignored(client):
    res = client.put("/api/preferences", json={**DEFAULT_PREFERENCES, "hacker": "x"})
    assert res.status_code == 200
    assert "hacker" not in res.json()


@pytest.mark.parametrize(
    "field, bad_value",
    [
        ("font_size", "mare"),
        ("font_size", None),
        ("letter_spacing", "lat"),
        ("line_height", [1.5]),
        ("reading_ruler_enabled", "poate"),
        ("syllable_highlight", {"a": 1}),
        ("tts_speed", "rapid"),
        ("extra_time_minutes", "o oră"),
        ("font_family", None),
    ],
)
def test_wrong_types_are_rejected_with_422(client, field, bad_value):
    res = client.put("/api/preferences", json={**DEFAULT_PREFERENCES, field: bad_value})
    assert res.status_code == 422


def test_rejected_update_does_not_change_stored_preferences(client):
    client.put("/api/preferences", json={**DEFAULT_PREFERENCES, "font_size": "mare"})
    assert client.get("/api/preferences").json() == DEFAULT_PREFERENCES


def test_malformed_json_returns_422(client):
    res = client.put("/api/preferences", content="{nu e json", headers={"Content-Type": "application/json"})
    assert res.status_code == 422


def test_preferences_survive_many_rapid_updates(client):
    for i in range(50):
        res = client.put("/api/preferences", json={**DEFAULT_PREFERENCES, "font_size": 14 + (i % 20)})
        assert res.status_code == 200
    assert client.get("/api/preferences").json()["font_size"] == 14 + (49 % 20)


def test_preferences_endpoint_rejects_unsupported_methods(client):
    assert client.delete("/api/preferences").status_code == 405
    assert client.post("/api/preferences", json=DEFAULT_PREFERENCES).status_code == 405
