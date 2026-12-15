"""Post-exam essay coach (Subiectul II). Only works on a *submitted* result, never during the exam."""
import json
import logging

from app.models.entities import ExamModel, ExamResultModel
from app.schemas.schemas import EssayFeedbackResponse
from app.services.ai.llm_client import LLMClient
from app.services.exam_service import MIN_ESSAY_WORDS, ExamService

logger = logging.getLogger(__name__)

ESSAY_COACH_PROMPT = """Ești Lumi, un profesor de limba română blând pentru elevi cu dislexie (clasa a VIII-a).
Elevul a TERMINAT simularea. Primești cerința, compunerea și măsurătorile ei.
Dă feedback constructiv, NU rescrie compunerea și nu scrie fragmente noi în locul elevului.
Reguli: propoziții scurte, maxim 3 elemente pe listă, fiecare element maxim 2 propoziții, ton cald.
Planul recomandat are 3 pași: Introducere -> Cuprins -> Încheiere.
Returnează exclusiv JSON: {"strengths": [..], "improvements": [..], "next_steps": [..]}"""

PLAN_STEPS = [
    "1. INTRODUCERE: spune cine, unde și când (2-3 propoziții).",
    "2. CUPRINS: povestește întâmplarea și o problemă apărută, cu 2 detalii despre loc.",
    "3. ÎNCHEIERE: cum s-a terminat și ce ai simțit sau ce ai învățat.",
]


class EssayNotFound(LookupError):
    pass


def _clean_list(value, limit=3):
    if not isinstance(value, list):
        raise ValueError("Format invalid.")
    items = [v.strip() for v in value if isinstance(v, str) and v.strip()][:limit]
    if not items:
        raise ValueError("Listă goală.")
    return items


def essay_feedback(db, result_id: str, question_id: str | None, use_llm: bool) -> EssayFeedbackResponse:
    result = db.get(ExamResultModel, result_id)
    if not result:
        raise EssayNotFound("Rezultatul nu a fost găsit")
    exam = db.get(ExamModel, result.exam_id)
    essays = [q for q in (exam.questions if exam else []) if q.get("type") == "essay"]
    question = next((q for q in essays if question_id in (None, q.get("id"))), None)
    if not question:
        raise EssayNotFound("Simularea nu are o compunere cu acest ID")

    text = (result.user_answers or {}).get(question["id"], "") or ""
    ev = ExamService.evaluate_essay(text, question.get("essay_keywords"))

    strengths = []
    if ev.word_count >= MIN_ESSAY_WORDS:
        strengths.append(f"Ai atins limita de {MIN_ESSAY_WORDS} de cuvinte. Bravo pentru efort!")
    if ev.paragraphs >= 3:
        strengths.append("Textul are trei părți clare: introducere, cuprins și încheiere.")
    if ev.lexical_diversity >= 0.45 and ev.word_count > 10:
        strengths.append("Folosești un vocabular variat.")
    if ev.keyword_coverage == 1 and ev.word_count > 10:
        strengths.append("Ai respectat tema cerută.")
    if not strengths:
        strengths.append("Ai avut curajul să începi. Acesta este primul pas!")

    response = EssayFeedbackResponse(
        result_id=result.id,
        question_id=question["id"],
        word_count=ev.word_count,
        paragraphs=ev.paragraphs,
        lexical_diversity=ev.lexical_diversity,
        keyword_coverage=ev.keyword_coverage,
        strengths=strengths[:3],
        improvements=ev.issues[:3] or ["Recitește textul cu voce tare și caută greșelile de scriere."],
        next_steps=(ev.tips + PLAN_STEPS)[:3] if ev.tips else PLAN_STEPS,
        source="heuristic",
    )

    if use_llm and text.strip():
        try:
            coached = LLMClient().complete_json(ESSAY_COACH_PROMPT, json.dumps({
                "cerinta": question.get("prompt", ""),
                "compunere": text,
                "masuratori": {
                    "cuvinte": ev.word_count, "paragrafe": ev.paragraphs,
                    "varietate_vocabular": ev.lexical_diversity, "respectarea_temei": ev.keyword_coverage,
                },
            }, ensure_ascii=False))
            response.strengths = _clean_list(coached.get("strengths"))
            response.improvements = _clean_list(coached.get("improvements"))
            response.next_steps = _clean_list(coached.get("next_steps"))
            response.source = "llm"
        except Exception as error:  # provider down, timeout, bad JSON -> keep the heuristic coach
            logger.warning("Essay coach LLM failed: %s", type(error).__name__)
    return response
