from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_student_id, validate_student_id
from app.core.database import get_db
from app.models.entities import ExamModel, ExamResultModel
from app.schemas.schemas import (
    ExamAttemptSummary, ExamDetail, ExamHistoryResponse, ExamHistoryStats, ExamResultResponse,
    ExamSubmissionRequest, ExamSummary,
)
from app.services.exam_service import ExamService

router = APIRouter(prefix="/exams", tags=["Examene & Simulări"])

# Fields that reveal the barem; stripped from the student payload during the exam.
SECRET_QUESTION_FIELDS = ("correct_answer", "accepted_answers", "essay_keywords")


@router.get("", response_model=List[ExamSummary])
def list_exams(db: Session = Depends(get_db)):
    """Returnează lista simulărilor de Evaluare Națională disponibile."""
    return db.query(ExamModel).order_by(ExamModel.id.asc()).all()


@router.get("/results", response_model=ExamHistoryResponse)
def list_exam_results(
    student_id: Optional[str] = None,
    student_name: Optional[str] = Query(default=None, max_length=100),
    exam_id: Optional[str] = None,
    limit: int = Query(default=50, ge=1, le=200),
    current_student: str = Depends(get_student_id),
    db: Session = Depends(get_db),
):
    """Istoricul simulărilor + indicatori de progres (cel mai bun scor, medie, evoluție).

    Fără `student_id`/`student_name`, întoarce istoricul elevului din antetul `X-Student-Id`."""
    query = db.query(ExamResultModel)
    if student_name:
        query = query.filter(ExamResultModel.student_name == student_name)
    if student_id or not student_name:
        query = query.filter(ExamResultModel.student_id == validate_student_id(student_id or current_student))
    if exam_id:
        query = query.filter(ExamResultModel.exam_id == exam_id)
    records = query.order_by(ExamResultModel.created_at.desc()).limit(limit).all()

    attempts = [
        ExamAttemptSummary(
            result_id=r.id, exam_id=r.exam_id, student_id=r.student_id, student_name=r.student_name,
            total_score=r.total_score, max_score=r.max_score, passed=r.total_score >= 50.0,
            mistakes_count=len(r.mistakes or []), duration_seconds=r.duration_seconds, created_at=r.created_at,
        )
        for r in records
    ]
    scores = [a.total_score for a in reversed(attempts)]  # chronological
    stats = ExamHistoryStats(attempts=len(scores))
    if scores:
        stats.best_score = max(scores)
        stats.average_score = round(sum(scores) / len(scores), 1)
        stats.first_score, stats.latest_score = scores[0], scores[-1]
        stats.improvement = round(scores[-1] - scores[0], 1)
    return ExamHistoryResponse(attempts=attempts, stats=stats)


@router.get("/results/{result_id}", response_model=ExamResultResponse)
def get_exam_result(result_id: str, db: Session = Depends(get_db)):
    """Preia raportul complet salvat al unei simulări anterioare."""
    record = db.get(ExamResultModel, result_id)
    if not record:
        raise HTTPException(status_code=404, detail="Rezultatul nu a fost găsit")
    return ExamService.to_response(record)


@router.get("/{exam_id}", response_model=ExamDetail)
def get_exam(exam_id: str, db: Session = Depends(get_db)):
    """Returnează subiectele simulării pregătite pentru elev (fără barem)."""
    exam = db.get(ExamModel, exam_id)
    if not exam:
        raise HTTPException(status_code=404, detail="Simularea cerută nu a fost găsită")

    safe_questions = [{**q, **{f: None for f in SECRET_QUESTION_FIELDS}} for q in exam.questions]
    return ExamDetail(
        id=exam.id,
        title=exam.title,
        year=exam.year,
        description=exam.description,
        standard_duration_minutes=exam.standard_duration_minutes,
        accommodated_duration_minutes=exam.accommodated_duration_minutes,
        reading_text=exam.reading_text,
        questions=safe_questions,
    )


@router.post("/submit", response_model=ExamResultResponse)
def submit_exam(
    submission: ExamSubmissionRequest,
    student_id: str = Depends(get_student_id),
    db: Session = Depends(get_db),
):
    """Evaluează simularea și generează raportul de greșeli și lecții recomandate."""
    try:
        return ExamService.evaluate_submission(db, submission, student_id=student_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
