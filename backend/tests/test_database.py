"""Schema & seeding (issue #5): idempotent upserts, FK wiring, preferences never overwritten."""
from sqlalchemy import inspect

from app.core.database import SessionLocal, engine
from app.models.entities import ExamModel, LessonModel, StudentProfileModel, UserPreferenceModel
from app.seed_data import seed_database


def _counts(db):
    return db.query(LessonModel).count(), db.query(ExamModel).count()


def test_seeding_twice_does_not_duplicate():
    with SessionLocal() as db:
        before = _counts(db)
    seed_database()
    with SessionLocal() as db:
        assert _counts(db) == before


def test_missing_lesson_is_reinserted_on_populated_database():
    """Regression for the old `if db.query(LessonModel).first(): return` early exit."""
    with SessionLocal() as db:
        lesson = db.query(LessonModel).order_by(LessonModel.order.desc()).first()
        lesson_id = lesson.id
        db.delete(lesson)
        db.commit()
        assert db.get(LessonModel, lesson_id) is None
    seed_database()
    with SessionLocal() as db:
        assert db.get(LessonModel, lesson_id) is not None


def test_seeding_keeps_saved_student_preferences():
    with SessionLocal() as db:
        pref = db.get(UserPreferenceModel, "default")
        original = pref.font_size
        pref.font_size = 27
        db.commit()
    seed_database()
    with SessionLocal() as db:
        pref = db.get(UserPreferenceModel, "default")
        assert pref.font_size == 27
        pref.font_size = original
        db.commit()


def test_default_student_profile_exists_and_owns_default_preferences():
    with SessionLocal() as db:
        assert db.get(StudentProfileModel, "default") is not None
        assert db.get(UserPreferenceModel, "default").student_id == "default"


def test_schema_has_foreign_keys_and_indexes():
    insp = inspect(engine)
    fks = {(fk["referred_table"], tuple(fk["constrained_columns"])) for fk in insp.get_foreign_keys("exam_results")}
    assert ("exams", ("exam_id",)) in fks
    assert ("student_profiles", ("student_id",)) in fks
    assert {"lesson_id", "student_id"} <= {c for fk in insp.get_foreign_keys("lesson_progress") for c in fk["constrained_columns"]}
    assert "ix_exam_results_created_at" in {ix["name"] for ix in insp.get_indexes("exam_results")}
    cols = {c["name"] for c in insp.get_columns("exam_results")}
    assert {"feedback_message", "duration_seconds", "accommodations_used"} <= cols
