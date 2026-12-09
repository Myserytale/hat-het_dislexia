# Database Schema

Our application currently uses SQLite with SQLAlchemy
to store lessons, exams, exam results and accessibility
preferences.

The diagram below shows the current database models.

The database models are defined in `backend/app/models/entities.py`.
The SQLite database is stored in `backend/hat_het_dislexia.db`
when the server is started from the backend folder.

## ER Diagram

```mermaid
erDiagram
    LESSONS {
        string id PK
        string title
        string category
        string difficulty
        integer order
        text summary
        text audio_summary
        json chunks
        json visual_scheme
        json tags
    }
    EXAMS {
        string id PK
        string title
        integer year
        text description
        integer standard_duration_minutes
        integer accommodated_duration_minutes
        json reading_text
        json questions
    }
    EXAM_RESULTS {
        string id PK
        string exam_id
        string student_name
        float total_score
        float max_score
        json user_answers
        json mistakes
        json recommendations
        string created_at
    }
    USER_PREFERENCES {
        string id PK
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

    EXAMS ||..o{ EXAM_RESULTS : "logical reference via exam_id"
```

## Tables

| Table | Description |
| --- | --- |
| `lessons` | Stores lessons, quizzes, visual schemes and educational content. |
| `exams` | Stores exam questions, reading texts and exam durations. |
| `exam_results` | Stores student answers, scores, mistakes and recommended lessons. |
| `user_preferences` | Stores accessibility settings such as font, theme and text-to-speech speed. |

## Keys and Relationships

All four models have a string `id` as their primary key.

The `exam_id` field in `exam_results` connects each result to
an exam. This relationship is managed by the backend rather
than through a foreign key.

Exam questions also contain references to related lessons,
which are stored inside the JSON data.

Accessibility preferences are stored using a default ID.

There are no additional unique constraints or foreign keys
defined in the current models.

## Required Fields

The following fields are defined as non-nullable in the models,
excluding primary keys:

| Table | Required fields |
| --- | --- |
| `lessons` | `title`, `category`, `summary`, `chunks` |
| `exams` | `title`, `reading_text`, `questions` |
| `exam_results` | `exam_id`, `user_answers`, `mistakes`, `recommendations`, `created_at` |
| `user_preferences` | None |

## Indexes

| Table | Indexes |
| --- | --- |
| `lessons` | `ix_lessons_id`, `ix_lessons_category` |
| `exams` | `ix_exams_id` |
| `exam_results` | `ix_exam_results_id`, `ix_exam_results_exam_id` |
| `user_preferences` | Primary key only |

## Future Migration to PostgreSQL

We currently use SQLite because it is easy to set up
and works well for local development.

We plan to switch to PostgreSQL 16 in the future.

Steps:

1. Back up the SQLite database.
2. Add the PostgreSQL driver.
3. Set up Alembic for database migrations.
4. Create the PostgreSQL database.
5. Update the DATABASE_URL.
6. Apply the migrations.
7. Import the existing data.
8. Test the application.