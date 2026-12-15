"""
Configurare comună pentru suita QA (Pytest).

IMPORTANT: variabila DATABASE_URL este setată ÎNAINTE ca aplicația să fie importată,
astfel încât testele rulează pe o bază de date SQLite temporară și NU modifică
fișierul de dezvoltare `hat_het_dislexia.db`.
"""
import atexit
import os
import shutil
import tempfile
from pathlib import Path

_TMP_DIR = tempfile.mkdtemp(prefix="hat_het_qa_")
os.environ["DATABASE_URL"] = "sqlite:///" + (Path(_TMP_DIR) / "qa_test.db").as_posix()

# Disable real LLM requests during automated testing
os.environ["AI_ENABLED"] = "false"

@atexit.register
def _cleanup_tmp_db():
    shutil.rmtree(_TMP_DIR, ignore_errors=True)


import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402
from app.core.database import run_migrations  # noqa: E402
from app.seed_data import seed_database  # noqa: E402

EXAM_ID = "simulare-en-romana-model-1"

# Răspunsurile corecte din baremul seed (opțiunile exacte afișate elevului)
CORRECT_MC_ANSWERS = {
    "q1": "B. Cățelușul Patrocle",
    "q2": "B. Spre seară (apusul soarelui)",
    "q3": "B. Epitet",
    "q4": "A. Diftong",
    "q5": "C. Nominativ (cine pășea?)",
    "q6": "B. poezie, aur",
    "q7": "C. Neutru",
}

# Compunere validă: exact 150 de cuvinte
ESSAY_150 = " ".join(["cuvânt"] * 150)


def make_essay(words: int) -> str:
    """Generează un text cu un număr exact de cuvinte."""
    return " ".join(["cuvânt"] * words)


@pytest.fixture(scope="session", autouse=True)
def _seeded_database():
    run_migrations()
    seed_database()
    yield


@pytest.fixture(scope="session")
def client():
    return TestClient(app)


@pytest.fixture
def perfect_answers():
    """Toate răspunsurile corecte + compunere de 150 de cuvinte."""
    answers = dict(CORRECT_MC_ANSWERS)
    answers["q8"] = ESSAY_150
    return answers


@pytest.fixture
def submit(client):
    """Helper: trimite o simulare și întoarce răspunsul HTTP."""

    def _submit(answers, student_name="Elev QA", exam_id=EXAM_ID):
        return client.post(
            "/api/exams/submit",
            json={"exam_id": exam_id, "student_name": student_name, "answers": answers},
        )

    return _submit


DEFAULT_PREFERENCES = {
    "font_family": "OpenDyslexic",
    "font_size": 19,
    "letter_spacing": 0.08,
    "line_height": 1.85,
    "color_theme": "pastel-cream",
    "reading_ruler_enabled": True,
    "tts_speed": 0.9,
    "syllable_highlight": False,
    "extra_time_minutes": 60,
}


@pytest.fixture
def reset_preferences(client):
    """Readuce preferințele la valorile implicite înainte și după test."""
    client.put("/api/preferences", json=DEFAULT_PREFERENCES)
    yield
    client.put("/api/preferences", json=DEFAULT_PREFERENCES)
