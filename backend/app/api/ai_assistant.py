import os

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.entities import LessonModel

from app.schemas.schemas import (
    AIAssistantRequest,
    AIAssistantResponse,
    EssayFeedbackRequest,
    EssayFeedbackResponse,
    TextSimplificationRequest,
    TextSimplificationResponse,
    SummaryRequest,
    SummaryResponse,
    QuizGenerationRequest,
    QuizGenerationResponse,
    SchemaGenerationRequest,
    SchemaGenerationResponse
)

from app.services.ai_tutor import AITutorService, ai_mode
from app.services.ai.essay_coach import EssayNotFound, essay_feedback
from app.services.ai.text_simplifier import TextSimplifier
from app.services.ai.summary_generator import SummaryGenerator
from app.services.ai.quiz_generator import QuizGenerator
from app.services.ai.schema_generator import SchemaGenerator


router = APIRouter(
    prefix="/ai",
    tags=["Asistent AI Ghidat"]
)


# Shared helper functions

def ensure_ai_enabled():

    if os.getenv("AI_ENABLED", "false").lower() != "true":

        raise HTTPException(
            status_code=503,
            detail="Funcționalitatea AI este indisponibilă."
        )


def get_lesson(db: Session, lesson_id: str):

    lesson = db.query(LessonModel).filter(
        LessonModel.id == lesson_id
    ).first()

    if not lesson:

        raise HTTPException(
            status_code=404,
            detail="Lecția nu a fost găsită."
        )

    return lesson


def extract_lesson_text(lesson):

    lesson_parts = [
        lesson.title or "",
        lesson.summary or ""
    ]

    for chunk in lesson.chunks or []:

        title = chunk.get("title", "") or ""
        content = chunk.get("content", "") or ""

        lesson_parts.append(
            f"{title}\n{content}"
        )

    return "\n\n".join(lesson_parts).strip()


# AI Tutor

@router.post(
    "/chat",
    response_model=AIAssistantResponse
)
def chat_with_tutor(
    request: AIAssistantRequest,
    db: Session = Depends(get_db)
):
    """
    Răspunde întrebărilor elevului în mod socratic (fără rezolvări directe).
    `context_id` = lecția deschisă (răspunsul se bazează pe ea), `history` = ultimele replici.
    În modul examen (`context_type == "exam"`) Lumi este oprit, conform regulamentului CES.
    """

    if request.context_type == "exam":

        raise HTTPException(
            status_code=403,
            detail=(
                "Lumi ia o pauză în timpul simulării oficiale. "
                "Conform regulamentului CES, la examen nu sunt permise indicii. "
                "Poți folosi în continuare citirea audio și rigla de citire. Succes!"
            )
        )

    lesson = None

    if request.context_id:

        lesson = db.get(LessonModel, request.context_id)

    return AITutorService.answer_with_llm(request, lesson)


# Post-exam essay coach

@router.post(
    "/essay-feedback",
    response_model=EssayFeedbackResponse
)
def essay_coach(
    request: EssayFeedbackRequest,
    db: Session = Depends(get_db)
):
    """Feedback constructiv pentru compunere, DUPĂ trimiterea simulării (pe baza `result_id`)."""

    try:

        return essay_feedback(
            db,
            request.result_id,
            request.question_id,
            use_llm=ai_mode() == "llm"
        )

    except EssayNotFound as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error


# Text Simplifier

@router.post(
    "/simplify",
    response_model=TextSimplificationResponse
)
def simplify_text(request: TextSimplificationRequest):

    ensure_ai_enabled()

    if not request.text.strip():

        raise HTTPException(
            status_code=400,
            detail="Textul este gol."
        )

    if len(request.text.strip()) > TextSimplifier.MAX_TEXT_LENGTH:

        raise HTTPException(
            status_code=400,
            detail="Textul este prea lung."
        )

    try:

        simplifier = TextSimplifier()

        result = simplifier.simplify(request.text)

        return TextSimplificationResponse(**result)

    except Exception as exc:

        raise HTTPException(
            status_code=503,
            detail="Simplificarea textului este indisponibilă."
        ) from exc


# Summary Generator

@router.post(
    "/summarize",
    response_model=SummaryResponse
)
def summarize_lesson(
    request: SummaryRequest,
    db: Session = Depends(get_db)
):

    ensure_ai_enabled()

    lesson = get_lesson(
        db,
        request.lesson_id
    )

    lesson_text = extract_lesson_text(lesson)

    if not lesson_text:

        raise HTTPException(
            status_code=400,
            detail="Materialul educațional este gol."
        )

    if len(lesson_text) > SummaryGenerator.MAX_TEXT_LENGTH:

        raise HTTPException(
            status_code=400,
            detail="Lecția este prea lungă."
        )

    try:

        generator = SummaryGenerator()

        result = generator.generate(lesson_text)

        return SummaryResponse(**result)

    except Exception as exc:

        raise HTTPException(
            status_code=503,
            detail="Generarea rezumatului este indisponibilă."
        ) from exc


# Quiz Generator

@router.post(
    "/generate-quiz",
    response_model=QuizGenerationResponse
)
def generate_quiz(
    request: QuizGenerationRequest,
    db: Session = Depends(get_db)
):

    ensure_ai_enabled()

    lesson = get_lesson(
        db,
        request.lesson_id
    )

    lesson_text = extract_lesson_text(lesson)

    if not lesson_text:

        raise HTTPException(
            status_code=400,
            detail="Materialul educațional este gol."
        )

    if len(lesson_text) > QuizGenerator.MAX_TEXT_LENGTH:

        raise HTTPException(
            status_code=400,
            detail="Lecția este prea lungă."
        )

    try:

        generator = QuizGenerator()

        result = generator.generate(lesson_text)

        return QuizGenerationResponse(**result)

    except Exception as exc:

        raise HTTPException(
            status_code=503,
            detail="Generarea quiz-ului este indisponibilă."
        ) from exc


# Schema Generator

@router.post(
    "/generate-schema",
    response_model=SchemaGenerationResponse
)
def generate_schema(
    request: SchemaGenerationRequest,
    db: Session = Depends(get_db)
):

    ensure_ai_enabled()

    # 1. Validate generation parameters

    mode = request.mode
    schema_type = request.schema_type

    concept = (request.concept or "").strip()

    custom_text = (request.custom_text or "").strip()

    if mode not in SchemaGenerator.ALLOWED_MODES:

        raise HTTPException(
            status_code=400,
            detail="Mod de generare invalid."
        )

    if schema_type not in SchemaGenerator.SCHEMA_LIMITS:

        raise HTTPException(
            status_code=400,
            detail="Tip de schemă invalid."
        )

    # 2. Validate requested concept

    if mode == "concept":

        if not concept:

            raise HTTPException(
                status_code=400,
                detail="Introdu conceptul pe care dorești să-l înțelegi."
            )

        if len(concept) > SchemaGenerator.MAX_CONCEPT_LENGTH:

            raise HTTPException(
                status_code=400,
                detail="Conceptul introdus este prea lung."
            )

    # 3. Select educational material

    if mode == "custom":

        if not custom_text:

            raise HTTPException(
                status_code=400,
                detail="Introdu un text educațional."
            )

        lesson_text = custom_text

    else:

        if not request.lesson_id:

            raise HTTPException(
                status_code=400,
                detail="Selectează o lecție."
            )

        lesson = get_lesson(
            db,
            request.lesson_id
        )

        lesson_text = extract_lesson_text(lesson)

    # 4. Validate educational material

    if not lesson_text:

        raise HTTPException(
            status_code=400,
            detail="Materialul educațional este gol."
        )

    if len(lesson_text) > SchemaGenerator.MAX_TEXT_LENGTH:

        raise HTTPException(
            status_code=400,
            detail="Materialul educațional este prea lung."
        )

    # 5. Generate personalized schema

    try:

        generator = SchemaGenerator()

        result = generator.generate(
            text=lesson_text,
            mode=mode,
            schema_type=schema_type,
            concept=concept
        )

        return SchemaGenerationResponse(**result)

    except ValueError as error:

        if str(error) == "GROQ_API_KEY is missing":

            raise HTTPException(
                status_code=503,
                detail="Generarea schemei este indisponibilă."
            ) from error

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    except Exception as exc:

        raise HTTPException(
            status_code=503,
            detail="Generarea schemei este indisponibilă."
        ) from exc