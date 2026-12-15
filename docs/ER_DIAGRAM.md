# Database Schema

The backend uses SQLAlchemy 2 with **Alembic** migrations. It runs on
**SQLite** (zero-config, local dev and tests) and **PostgreSQL 16** (production / Docker
`postgres` profile). Models live in `backend/app/models/entities.py`, migrations in
`backend/alembic/versions/`.

## ER Diagram

```mermaid
erDiagram
    STUDENT_PROFILES ||--o| USER_PREFERENCES : "has settings"
    STUDENT_PROFILES ||--o{ EXAM_RESULTS : "takes"
    STUDENT_PROFILES ||--o{ LESSON_PROGRESS : "tracks"
    LESSONS ||--o{ LESSON_PROGRESS : "progress on"
    EXAMS ||--o{ EXAM_RESULTS : "graded as"
    LESSONS ||..o{ EXAMS : "related_lesson_id (inside questions JSON)"

    STUDENT_PROFILES {
        string id PK
        string display_name "NOT NULL, max 100"
        datetime created_at "NOT NULL, tz-aware"
    }
    USER_PREFERENCES {
        string id PK "legacy row id = 'default'"
        string student_id FK, UK "-> student_profiles.id, ON DELETE CASCADE"
        string font_family
        integer font_size
        float letter_spacing
        float line_height
        string color_theme
        boolean reading_ruler_enabled
        float tts_speed
        boolean syllable_highlight
        integer extra_time_minutes
    }
    LESSONS {
        string id PK
        string title "NOT NULL"
        string category "NOT NULL, indexed"
        string difficulty
        integer order
        text summary "NOT NULL"
        text audio_summary
        json chunks "NOT NULL"
        json visual_scheme
        json tags
    }
    LESSON_PROGRESS {
        integer id PK "autoincrement"
        string student_id FK "-> student_profiles.id, CASCADE, indexed"
        string lesson_id FK "-> lessons.id, CASCADE, indexed"
        json completed_chunks "NOT NULL, list of chunk_index"
        json quiz_scores "NOT NULL, {chunk_index: bool}"
        boolean completed "NOT NULL"
        datetime updated_at "NOT NULL"
    }
    EXAMS {
        string id PK
        string title "NOT NULL"
        integer year
        text description
        integer standard_duration_minutes
        integer accommodated_duration_minutes
        json reading_text "NOT NULL"
        json questions "NOT NULL"
    }
    EXAM_RESULTS {
        string id PK
        string exam_id FK "-> exams.id, CASCADE, indexed"
        string student_id FK "-> student_profiles.id, SET NULL, indexed"
        string student_name
        float total_score
        float max_score
        json user_answers "NOT NULL"
        json mistakes "NOT NULL"
        json recommendations "NOT NULL"
        text feedback_message
        integer duration_seconds
        json accommodations_used "NOT NULL"
        datetime created_at "NOT NULL, indexed"
    }
```

## Keys, constraints & indexes

| Table | PK | FK | Unique | Indexes |
| --- | --- | --- | --- | --- |
| `student_profiles` | `id` | – | – | PK |
| `user_preferences` | `id` | `student_id → student_profiles.id` (CASCADE) | `student_id` | PK, unique |
| `lessons` | `id` | – | – | `ix_lessons_id`, `ix_lessons_category` |
| `lesson_progress` | `id` | `student_id → student_profiles.id`, `lesson_id → lessons.id` (CASCADE) | `uq_lesson_progress_student_lesson (student_id, lesson_id)` | `ix_lesson_progress_student_id`, `ix_lesson_progress_lesson_id` |
| `exams` | `id` | – | – | `ix_exams_id` |
| `exam_results` | `id` | `exam_id → exams.id` (CASCADE), `student_id → student_profiles.id` (SET NULL) | – | `ix_exam_results_id`, `ix_exam_results_exam_id`, `ix_exam_results_student_id`, `ix_exam_results_created_at` |

Notes:
- JSON columns use SQLAlchemy `JSON` (SQLite `JSON` text, PostgreSQL `json`).
- Timestamps are `DateTime(timezone=True)` (`TIMESTAMP WITH TIME ZONE` on PostgreSQL), filled in UTC by the models.
- SQLite enforces foreign keys via `PRAGMA foreign_keys=ON` on every connection (`app/core/database.py`).
- Question → lesson links (`related_lesson_id`) live inside the `exams.questions` JSON; `tests/test_content_integrity.py` verifies they point to real lessons.

## Migrations

The app runs `alembic upgrade head` on startup (`run_migrations()` in `app/core/database.py`), then
seeds content. By hand:

```bash
cd backend
alembic upgrade head                          # apply migrations
alembic revision --autogenerate -m "change"   # after editing entities.py
alembic downgrade -1                          # roll back one step
python -m app.seed_data                       # migrate + seed
```

`DATABASE_URL` is read from the environment / `.env` (not from `alembic.ini`).

## Seeding

`seed_database()` is idempotent:
- lessons and exams are **upserted by `id`** (`session.merge`), so new or edited curriculum content reaches
  databases that already contain data;
- the `default` student profile and its preferences are created **only if missing** — a student's saved
  settings are never overwritten.

## SQLite → PostgreSQL 16

1. Start PostgreSQL: `docker compose --profile postgres up -d postgres`.
2. Point the backend at it (a plain `postgresql://` URL is rewritten to the psycopg 3 driver automatically):
   `DATABASE_URL=postgresql://hat_het_user:hat_het_password@localhost:5432/hat_het_db`
3. Create the schema and content: `cd backend && python -m app.seed_data`.
4. Optional — copy student data (results, progress, preferences) from an old SQLite file, e.g. with
   `pgloader sqlite:///path/hat_het_dislexia.db postgresql://...` using `--with "data only"`, or export/import
   the four student tables as CSV. Lessons and exams need no copying: seeding recreates them.
5. Check `GET /health` → `"db_dialect": "postgresql"`.

> SQLite files created **before** Alembic was introduced (via `create_all`) have an incompatible schema.
> They only contain seed data, so delete `backend/hat_het_dislexia.db` and restart.
