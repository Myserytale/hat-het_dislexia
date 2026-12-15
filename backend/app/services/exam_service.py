import re
import uuid
from dataclasses import dataclass, field
from typing import List, Optional

from sqlalchemy.orm import Session

from app.core.text import edit_distance, normalize_loose, normalize_text, words
from app.models.entities import ExamModel, ExamResultModel, LessonModel
from app.schemas.schemas import ExamResultResponse, ExamSubmissionRequest, MistakeItem, RecommendedLesson

EX_OFFICIO = 10.0
MIN_ESSAY_WORDS = 150


@dataclass
class EssayEvaluation:
    word_count: int
    paragraphs: int
    lexical_diversity: float
    keyword_coverage: float
    fraction: float  # 0..1 of the question's points
    issues: List[str] = field(default_factory=list)
    tips: List[str] = field(default_factory=list)


class ExamService:
    # ------------------------------------------------------------------ #
    # Submission
    # ------------------------------------------------------------------ #
    @staticmethod
    def evaluate_submission(
        db: Session, submission: ExamSubmissionRequest, student_id: Optional[str] = None
    ) -> ExamResultResponse:
        exam = db.get(ExamModel, submission.exam_id)
        if not exam:
            raise ValueError(f"Examenul cu ID-ul {submission.exam_id} nu a fost găsit.")

        questions = exam.questions
        user_answers = submission.answers

        unknown = set(user_answers) - {q.get("id") for q in questions}
        if unknown:
            raise ValueError(f"Răspunsuri pentru întrebări inexistente: {', '.join(sorted(unknown))}")

        total_score = EX_OFFICIO
        mistakes: List[MistakeItem] = []
        missed_lesson_ids: List[str] = []  # ordered, unique

        def miss(q, user_answer, correct_answer, points_lost, explanation, tip, default_section, default_topic):
            rel_lesson = q.get("related_lesson_id", "")
            if rel_lesson and rel_lesson not in missed_lesson_ids:
                missed_lesson_ids.append(rel_lesson)
            mistakes.append(MistakeItem(
                question_id=q.get("id"),
                section=q.get("section", default_section),
                prompt=q.get("prompt", ""),
                user_answer=user_answer,
                correct_answer=correct_answer,
                points_lost=round(points_lost, 2),
                rubric_explanation=explanation,
                related_lesson_id=rel_lesson,
                topic=q.get("topic", default_topic),
                encouraging_tip=tip,
            ))

        for q in questions:
            q_type = q.get("type")
            q_points = float(q.get("points", 6.0))
            correct_ans = q.get("correct_answer", "") or ""
            user_ans = (user_answers.get(q.get("id"), "") or "").strip()

            if q_type in ("multiple_choice", "short_answer"):
                accepted = [correct_ans, *(q.get("accepted_answers") or [])]
                if any(ExamService.is_correct_answer(user_ans, a, q_type) for a in accepted):
                    total_score += q_points
                else:
                    miss(q, user_ans or "(Necompletat)", correct_ans, q_points,
                         q.get("rubric_explanation", ""),
                         f"Nu te descuraja! Reține secretul: {q.get('rubric_explanation')}",
                         "Subiectul I", "Gramatică")

            elif q_type == "essay":
                ev = ExamService.evaluate_essay(user_ans, q.get("essay_keywords"))
                awarded = round(q_points * ev.fraction * 2) / 2  # barem: half-point steps
                total_score += awarded
                if awarded < q_points:
                    if ev.word_count <= 10:
                        shown = user_ans[:50] + "..." if user_ans else "(Necompletat)"
                    else:
                        shown = f"Text de {ev.word_count} cuvinte, {ev.paragraphs} paragraf(e)"
                    miss(q, shown,
                         f"Minimum {MIN_ESSAY_WORDS} de cuvinte, cu Introducere, Cuprins și Încheiere, "
                         "vocabular variat și respectarea temei",
                         q_points - awarded,
                         " ".join(ev.issues) or q.get("rubric_explanation", ""),
                         " ".join(ev.tips) or "Folosește schema vizuală din lecția de compunere: "
                                              "Cine? Unde? Când? -> Aventura -> Cum s-a încheiat.",
                         "Subiectul II", "Redactare narativă")

        total_score = min(100.0, max(EX_OFFICIO, round(total_score, 1)))

        recommendations: List[RecommendedLesson] = []
        for l_id in missed_lesson_ids:
            lesson_obj = db.get(LessonModel, l_id)
            if lesson_obj:
                recommendations.append(RecommendedLesson(
                    lesson_id=lesson_obj.id,
                    title=lesson_obj.title,
                    category=lesson_obj.category,
                    reason="Exersează conceptele din această lecție pentru a-ți asigura punctajul complet la subiectele similare.",
                ))

        if not recommendations:
            any_lesson = db.query(LessonModel).order_by(LessonModel.order.asc()).first()
            if any_lesson:
                recommendations.append(RecommendedLesson(
                    lesson_id=any_lesson.id,
                    title=any_lesson.title,
                    category=any_lesson.category,
                    reason="Felicitări pentru un scor excelent! Poți continua să aprofundezi lecțiile pentru relaxare.",
                ))

        record = ExamResultModel(
            id=uuid.uuid4().hex[:12],
            exam_id=submission.exam_id,
            student_id=student_id,
            student_name=submission.student_name,
            total_score=total_score,
            max_score=100.0,
            user_answers=submission.answers,
            mistakes=[m.model_dump() for m in mistakes],
            recommendations=[r.model_dump() for r in recommendations],
            feedback_message=ExamService.feedback_for(total_score),
            duration_seconds=submission.duration_seconds,
            accommodations_used=submission.accommodations_used,
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        return ExamService.to_response(record)

    @staticmethod
    def feedback_for(total_score: float) -> str:
        if total_score >= 85:
            return "Excelent! Ai demonstrat o stăpânire deosebită a cerințelor de examen. Ai un ritm grozav de învățare!"
        if total_score >= 70:
            return "Foarte bine! Te afli pe drumul cel bun. Cu puțin exercițiu la capitolele recomandate mai jos, vei lua o notă de top!"
        if total_score >= 50:
            return "Bun efort! Este un punct de plecare curajos. Fiecare greșeală este o oportunitate de a învăța mai bine pas cu pas."
        return "Important este că ai terminat simularea! Nu uita: ai la dispoziție lecțiile pe bucăți mici și schemele vizuale pentru a recupera."

    @staticmethod
    def to_response(record: ExamResultModel) -> ExamResultResponse:
        mistakes = record.mistakes or []
        return ExamResultResponse(
            result_id=record.id,
            exam_id=record.exam_id,
            student_id=record.student_id,
            student_name=record.student_name,
            total_score=record.total_score,
            max_score=record.max_score,
            passed=record.total_score >= 50.0,
            mistakes_count=len(mistakes),
            mistakes=mistakes,
            recommendations=record.recommendations or [],
            feedback_message=record.feedback_message or ExamService.feedback_for(record.total_score),
            duration_seconds=record.duration_seconds,
            accommodations_used=record.accommodations_used or {},
            created_at=record.created_at,
        )

    # ------------------------------------------------------------------ #
    # Subiectul II - essay rubric
    # ------------------------------------------------------------------ #
    @staticmethod
    def evaluate_essay(text: str, keyword_groups: Optional[List[List[str]]] = None) -> EssayEvaluation:
        """Rubric (fractions of the item's points):
        40% length (>=150 words full, >=80 70%, >10 20%; halved for repetitive filler), 25% structure (3+ paragraphs),
        20% lexical diversity (anti-repetition), 15% respecting the topic (keyword groups).
        <=10 words scores 0. ponytail: heuristic barem; real MEC grading needs a teacher or the AI essay coach."""
        tokens = words(text)  # normalized, for diversity / keywords
        n = len([w for w in (text or "").split() if re.search(r"\w", w)])  # words as the student counts them
        paragraphs = len([p for p in re.split(r"\n\s*\n|\n", text or "") if len(p.split()) >= 5])
        diversity = len(set(tokens)) / n if n else 0.0
        if keyword_groups:
            hits = sum(1 for g in keyword_groups if any(normalize_text(k) in tok for k in g for tok in tokens))
            coverage = hits / len(keyword_groups)
        else:
            coverage = 1.0

        ev = EssayEvaluation(n, paragraphs, round(diversity, 2), round(coverage, 2), 0.0)
        if n <= 10:
            ev.issues.append("Compunerea are nevoie de mai multă dezvoltare și respectarea celor trei părți: "
                             "introducere, cuprins, încheiere.")
            ev.tips.append("Folosește schema vizuală din lecția de compunere: Cine? Unde? Când? -> Aventura -> "
                           "Cum s-a încheiat.")
            return ev

        length = 1.0 if n >= MIN_ESSAY_WORDS else 0.7 if n >= 80 else 0.2
        structure = 1.0 if paragraphs >= 3 else 0.5 if paragraphs == 2 else 0.0
        variety = min(1.0, max(0.0, (diversity - 0.2) / 0.25))  # <=0.2 -> 0, >=0.45 -> 1
        length *= 0.5 + 0.5 * variety  # padding with repeated sentences does not count as full length

        if length < 1:
            ev.issues.append(f"Compunerea ta are idei bune, dar a avut {n} cuvinte (sub limita de {MIN_ESSAY_WORDS}). "
                             "La examen, limita minimă aduce punctajul maxim de redactare!")
            ev.tips.append(f"Data viitoare adaugă o scurtă descriere a locului sau a emoțiilor tale pentru a trece "
                           f"ușor de {MIN_ESSAY_WORDS} de cuvinte!")
        if structure < 1:
            ev.issues.append("Textul nu este împărțit clar în Introducere, Cuprins și Încheiere.")
            ev.tips.append("Lasă un rând liber între cele trei părți: fiecare parte este un paragraf separat.")
        if variety < 1:
            ev.issues.append("Multe cuvinte sau propoziții se repetă.")
            ev.tips.append("Caută sinonime și adaugă detalii noi în loc să repeți aceeași propoziție.")
        if coverage < 1:
            ev.issues.append("Compunerea nu respectă complet tema cerută.")
            ev.tips.append("Recitește cerința și subliniază cuvintele-cheie înainte să scrii.")

        ev.fraction = round(0.40 * length + 0.25 * structure + 0.20 * variety + 0.15 * coverage, 4)
        return ev

    # ------------------------------------------------------------------ #
    # Subiectul I - closed items
    # ------------------------------------------------------------------ #
    @staticmethod
    def normalize_answer(answer: str) -> str:
        return normalize_text(answer)

    @staticmethod
    def is_correct_answer(user_answer: str, correct_answer: str, question_type: str) -> bool:
        user = normalize_text(user_answer)
        correct = normalize_text(correct_answer or "")
        if not user or not correct:
            return False
        if user == correct:
            return True

        if question_type == "multiple_choice":
            user_choice = re.fullmatch(r"([a-d])[.)]?", user)
            correct_choice = re.match(r"^([a-d])[.)](?:\s|$)", correct)
            if user_choice and correct_choice:
                return user_choice[1] == correct_choice[1]
            # the option text without its letter ("Epitet" for "B. Epitet")
            return bool(correct_choice) and user == correct[correct_choice.end():].strip()

        if question_type == "short_answer":
            u, c = normalize_loose(user_answer), normalize_loose(correct_answer)
            if u == c:
                return True
            # Dyslexia-friendly: one slip (swapped/missing/extra letter) in answers of 6+ letters.
            # ponytail: fixed threshold; per-question `accepted_answers` covers real variants.
            return len(c) >= 6 and edit_distance(u, c) <= 1

        return False
