from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.text import normalize_text
from app.models.entities import LessonModel
from app.schemas.schemas import LessonBase, LessonDetail

router = APIRouter(prefix="/lessons", tags=["Lecții"])


@router.get("", response_model=List[LessonBase])
def get_all_lessons(
    category: Optional[str] = None,
    difficulty: Optional[str] = None,
    tag: Optional[str] = None,
    q: Optional[str] = Query(default=None, max_length=100, description="Căutare în titlu, rezumat și etichete"),
    db: Session = Depends(get_db),
):
    """Returnează lecțiile, filtrabile după categorie, dificultate, etichetă și căutare text.

    Căutarea și eticheta ignoră diacriticele și majusculele („silaba” găsește „silabă”)."""
    query = db.query(LessonModel).order_by(LessonModel.order.asc())
    if category:
        query = query.filter(LessonModel.category == category)
    if difficulty:
        query = query.filter(LessonModel.difficulty == difficulty)
    lessons = query.all()

    # ponytail: filtering in Python (diacritic-insensitive, works on JSON tags in SQLite & PG);
    # move to SQL / full-text search if the curriculum grows to hundreds of lessons.
    if tag:
        wanted = normalize_text(tag)
        lessons = [lesson for lesson in lessons if wanted in {normalize_text(t) for t in lesson.tags or []}]
    if q and q.strip():
        terms = normalize_text(q).split()
        def haystack(lesson):
            return normalize_text(" ".join([lesson.title, lesson.summary, lesson.category, *(lesson.tags or [])]))
        lessons = [lesson for lesson in lessons if all(t in haystack(lesson) for t in terms)]
    return lessons


@router.get("/{lesson_id}", response_model=LessonDetail)
def get_lesson_by_id(lesson_id: str, db: Session = Depends(get_db)):
    """Returnează o lecție completă cu fragmente (chunks) și schemă vizuală."""
    lesson = db.query(LessonModel).filter(LessonModel.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lecția nu a fost găsită")
    return lesson
