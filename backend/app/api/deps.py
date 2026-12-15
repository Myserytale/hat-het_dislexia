import re
from typing import Optional

from fastapi import Depends, Header, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.entities import StudentProfileModel

DEFAULT_STUDENT_ID = "default"
_STUDENT_ID = re.compile(r"^[A-Za-z0-9_-]{1,64}$")


def validate_student_id(student_id: str) -> str:
    if not _STUDENT_ID.match(student_id):
        raise HTTPException(status_code=422, detail="ID de elev invalid (litere, cifre, - sau _, max 64).")
    return student_id


def ensure_student(db: Session, student_id: str) -> StudentProfileModel:
    student = db.get(StudentProfileModel, student_id)
    if not student:
        db.add(StudentProfileModel(id=student_id, display_name="Elev"))
        try:
            db.commit()
        except IntegrityError:  # a parallel first request created it a moment ago
            db.rollback()
        student = db.get(StudentProfileModel, student_id)
    return student


def get_student_id(
    x_student_id: Optional[str] = Header(default=None, description="ID-ul profilului de elev (implicit: default)"),
    db: Session = Depends(get_db),
) -> str:
    """Lightweight session scoping: the frontend sends `X-Student-Id`; unknown ids get a profile on first use."""
    student_id = validate_student_id(x_student_id or DEFAULT_STUDENT_ID)
    ensure_student(db, student_id)
    return student_id
