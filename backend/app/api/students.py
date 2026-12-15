import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import validate_student_id
from app.core.database import get_db
from app.models.entities import StudentProfileModel
from app.schemas.schemas import StudentProfile, StudentProfileCreate

router = APIRouter(prefix="/students", tags=["Profil Elev"])


@router.post("", response_model=StudentProfile, status_code=201)
def create_student(data: StudentProfileCreate, db: Session = Depends(get_db)):
    """Creează un profil de elev. ID-ul primit se trimite apoi în antetul `X-Student-Id`."""
    student = StudentProfileModel(id=uuid.uuid4().hex, display_name=data.display_name.strip())
    db.add(student)
    db.commit()
    db.refresh(student)
    return student


@router.get("/{student_id}", response_model=StudentProfile)
def get_student(student_id: str, db: Session = Depends(get_db)):
    student = db.get(StudentProfileModel, validate_student_id(student_id))
    if not student:
        raise HTTPException(status_code=404, detail="Profilul elevului nu a fost găsit")
    return student
