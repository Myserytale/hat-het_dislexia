from fastapi import APIRouter, Depends
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_student_id
from app.core.database import get_db
from app.models.entities import UserPreferenceModel
from app.schemas.schemas import UserPreferences

router = APIRouter(prefix="/preferences", tags=["Preferințe Accesibilitate"])

FIELDS = list(UserPreferences.model_fields)


def _get_or_create(db: Session, student_id: str) -> UserPreferenceModel:
    query = db.query(UserPreferenceModel).filter(UserPreferenceModel.student_id == student_id)
    pref = query.first()
    if not pref:
        db.add(UserPreferenceModel(id=student_id, student_id=student_id, **UserPreferences().model_dump()))
        try:
            db.commit()
        except IntegrityError:  # created concurrently by a parallel first request
            db.rollback()
        pref = query.first()
    return pref


@router.get("", response_model=UserPreferences)
def get_preferences(student_id: str = Depends(get_student_id), db: Session = Depends(get_db)):
    """Preia setările de accesibilitate ale elevului (font, culori pastelate, riglă, viteză audio)."""
    pref = _get_or_create(db, student_id)
    return UserPreferences(**{f: getattr(pref, f) for f in FIELDS})


@router.put("", response_model=UserPreferences)
def update_preferences(data: UserPreferences, student_id: str = Depends(get_student_id), db: Session = Depends(get_db)):
    """Salvează noile preferințe de vizualizare și adaptare."""
    pref = _get_or_create(db, student_id)
    for f in FIELDS:
        setattr(pref, f, getattr(data, f))
    db.commit()
    return data
