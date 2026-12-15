from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_student_id
from app.core.database import get_db
from app.models.entities import ExamResultModel, LessonModel, LessonProgressModel
from app.schemas.schemas import LessonProgress, LessonProgressUpdate, ProgressOverview

router = APIRouter(prefix="/progress", tags=["Progres Lecții"])


def _to_schema(row: LessonProgressModel) -> LessonProgress:
    return LessonProgress(
        lesson_id=row.lesson_id,
        completed_chunks=row.completed_chunks or [],
        quiz_scores=row.quiz_scores or {},
        completed=row.completed,
        updated_at=row.updated_at,
    )


@router.get("", response_model=ProgressOverview)
def get_progress(student_id: str = Depends(get_student_id), db: Session = Depends(get_db)):
    """Progresul elevului: fragmente parcurse, quiz-uri, lecții terminate și lecțiile recomandate la ultima simulare."""
    rows = db.query(LessonProgressModel).filter(LessonProgressModel.student_id == student_id).all()
    total = db.query(LessonModel).count()
    done = {r.lesson_id for r in rows if r.completed}

    latest = (
        db.query(ExamResultModel)
        .filter(ExamResultModel.student_id == student_id)
        .order_by(ExamResultModel.created_at.desc())
        .first()
    )
    recommended = [r["lesson_id"] for r in (latest.recommendations if latest else [])]

    return ProgressOverview(
        student_id=student_id,
        items=[_to_schema(r) for r in rows],
        completed_lessons=len(done),
        total_lessons=total,
        percent_complete=round(100 * len(done) / total, 1) if total else 0.0,
        recommended_lessons=recommended,
        recommended_completed=sum(1 for lid in recommended if lid in done),
    )


@router.put("/{lesson_id}", response_model=LessonProgress)
def update_progress(
    lesson_id: str,
    data: LessonProgressUpdate,
    student_id: str = Depends(get_student_id),
    db: Session = Depends(get_db),
):
    """Salvează progresul unei lecții (starea completă: fragmente, quiz-uri, finalizare)."""
    lesson = db.get(LessonModel, lesson_id)
    if not lesson:
        raise HTTPException(status_code=404, detail="Lecția nu a fost găsită")

    valid_chunks = {c.get("chunk_index") for c in lesson.chunks or []}
    unknown = set(data.completed_chunks) - valid_chunks
    if unknown:
        raise HTTPException(status_code=422, detail=f"Fragmente inexistente în lecție: {sorted(unknown)}")

    row = (
        db.query(LessonProgressModel)
        .filter(LessonProgressModel.student_id == student_id, LessonProgressModel.lesson_id == lesson_id)
        .first()
    )
    if not row:
        row = LessonProgressModel(student_id=student_id, lesson_id=lesson_id)
        db.add(row)
    row.completed_chunks = sorted(set(data.completed_chunks))
    row.quiz_scores = data.quiz_scores
    row.completed = data.completed
    db.commit()
    db.refresh(row)
    return _to_schema(row)
