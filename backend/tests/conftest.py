"""
Configurare comună pentru suita QA (Pytest).

PostgreSQL: `TEST_DATABASE_URL=postgresql+psycopg://user:pass@host/db pytest` (baza este golită la start).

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
# TEST_DATABASE_URL (e.g. a throw-away PostgreSQL in CI) is WIPED at session start: never point it at real data.
TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL")
os.environ["DATABASE_URL"] = TEST_DATABASE_URL or "sqlite:///" + (Path(_TMP_DIR) / "qa_test.db").as_posix()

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

# Text narativ variat (vocabular bogat, tema: pădure + animal de companie), folosit ca sursă pentru
# compuneri de lungime exactă care respectă baremul (3 paragrafe, fără repetiții, tema respectată).
_ESSAY_SOURCE = (
    "Într-o dimineață senină de octombrie am pornit spre pădurea de lângă satul bunicilor împreună cu "
    "câinele meu Azor. Frunzele ruginii foșneau sub tălpi, iar aerul rece mirosea a ciuperci și a "
    "mușchi umed. Azor alerga vesel înainte, adulmecând fiecare cărare ascunsă printre tufișuri. "
    "Deodată, prietenul meu patruped s-a oprit brusc lângă un stejar bătrân și a început să latre "
    "neliniștit. M-am apropiat încet și am descoperit un pui de căprioară prins între crengi uscate. "
    "Animalul tremura speriat, cu ochii mari și umezi, privindu-ne fără să se miște. Am îngenuncheat "
    "cu grijă, am vorbit liniștit și am desfăcut ramurile una câte una, fără grabă. Azor stătea "
    "cuminte alături, parcă înțelegând că trebuie să fie răbdător. După câteva minute lungi, micuța "
    "viețuitoare s-a ridicat stângaci pe picioarele subțiri și a fugit spre luminiș, unde o aștepta "
    "mama ei. Am rămas amândoi nemișcați, urmărind cum dispar printre trunchiurile înalte ale "
    "fagilor. Pe drumul de întoarcere soarele cobora domol peste dealuri, colorând cerul în nuanțe "
    "de portocaliu și violet. Simțeam o bucurie caldă în piept, ca și cum aș fi primit un dar "
    "neprețuit. Am mângâiat blana moale a lui Azor și i-am promis o recompensă gustoasă acasă. "
    "Aventura aceasta m-a învățat că bunătatea și răbdarea pot salva o viață, iar un prieten "
    "credincios face orice drum mai frumos. De atunci, ori de câte ori trec pe lângă stejarul "
    "acela, îmi amintesc privirea recunoscătoare a puiului și zâmbesc fericit, mulțumit că "
    "am ales să ajut în loc să trec nepăsător mai departe spre casă."
).split()


def make_essay(words: int) -> str:
    """Compunere cu exact `words` cuvinte, în 3 paragrafe (Introducere / Cuprins / Încheiere)."""
    tokens = [_ESSAY_SOURCE[i % len(_ESSAY_SOURCE)] for i in range(words)]
    a, b = words // 3, 2 * words // 3
    return "\n\n".join(" ".join(part) for part in (tokens[:a], tokens[a:b], tokens[b:]) if part)


def make_repetitive_essay(words: int) -> str:
    """Text de umplutură (aceeași propoziție repetată), fără paragrafe."""
    sentence = "Am fost în pădure cu câinele meu. ".split()
    return " ".join(sentence[i % len(sentence)] for i in range(words))


ESSAY_150 = make_essay(150)


@pytest.fixture(scope="session", autouse=True)
def _seeded_database():
    if TEST_DATABASE_URL:  # external DB: start from an empty schema so runs are repeatable
        from app.core.database import Base, engine
        from sqlalchemy import text

        Base.metadata.drop_all(engine)
        with engine.begin() as conn:
            conn.execute(text("DROP TABLE IF EXISTS alembic_version"))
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
