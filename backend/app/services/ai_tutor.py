import os
import logging
import re

from dotenv import load_dotenv

from app.schemas.schemas import (
    AIAssistantRequest,
    AIAssistantResponse
)

from app.services.ai.llm_client import LLMClient
from app.services.ai.guardrails import Guardrails

load_dotenv()

logger = logging.getLogger(__name__)

MAX_CONSECUTIVE_SENTENCES = 2
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-ZĂÂÎȘȚ«\"(])")


def dyslexia_format(text: str) -> str:
    """Short paragraphs: never more than 2 sentences in a row on one line; bullet lines are kept."""
    lines = []
    for paragraph in (text or "").split("\n"):
        sentences = _SENTENCE_END.split(paragraph.strip()) if paragraph.strip() else [""]
        for i in range(0, len(sentences), MAX_CONSECUTIVE_SENTENCES):
            lines.append(" ".join(sentences[i:i + MAX_CONSECUTIVE_SENTENCES]))
    return "\n".join(lines).strip()


def ai_enabled() -> bool:
    return os.getenv("AI_ENABLED", "false").lower() == "true"


def ai_mode() -> str:
    """`llm` when an LLM provider is enabled and configured, else the offline `heuristic` tutor."""
    return "llm" if ai_enabled() and LLMClient.configured_provider() else "heuristic"


def lesson_context_text(lesson) -> str:
    """Lesson chunks + visual scheme as grounding material for the LLM (quiz answers excluded)."""
    if not lesson:
        return ""
    parts = [f"{lesson.title}\n{lesson.summary}"]
    for chunk in lesson.chunks or []:
        parts.append(f"{chunk.get('title', '')}\n{chunk.get('content', '')}")
    scheme = lesson.visual_scheme or {}
    nodes = {n["id"]: n["label"] for n in scheme.get("nodes", [])}
    for edge in scheme.get("edges", []):
        parts.append(f"{nodes.get(edge['from_node'], edge['from_node'])} {edge['relation']} "
                     f"{nodes.get(edge['to_node'], edge['to_node'])}")
    return "\n\n".join(parts)


# --------------------------------------------------------------------------- #
# Offline Socratic heuristic engine
# Keywords are regexes matched on the flat text (no diacritics, hyphen -> space), with word
# boundaries, so "silaba" finds the syllable topic but "ocazie"/"cazan" do not trigger "caz".
# Order matters: the first matching topic answers.
# --------------------------------------------------------------------------- #
def _topic(patterns, reply, questions, encouragement):
    return re.compile(r"\b(" + "|".join(patterns) + r")\b"), AIAssistantResponse(
        reply=reply, guiding_questions=questions, encouragement=encouragement)


TOPICS = [
    _topic(
        [r"substantiv\w*", r"caz(ul|uri|urile|ului|urilor)?", r"genitiv\w*", r"acuzativ\w*",
         r"nominativ\w*", r"dativ\w*", r"vocativ\w*"],
        "Pentru substantive, cel mai mare ajutor este întrebarea magică! ✨\n\n• Cine face acțiunea? ➡️ Cazul Nominativ (Subiect)\n• Pe cine? sau Ce? ➡️ Cazul Acuzativ\n• Al cui? sau A cui? ➡️ Cazul Genitiv\n• Cui dai ceva? ➡️ Cazul Dativ",
        ["Ce întrebare poți pune pentru cuvântul tău?", "Poți număra cuvântul cu «un» sau «o»?"],
        "Gândește-te la întrebare ca la o cheiță care descuie cazul potrivit!",
    ),
    _topic(
        [r"diftong\w*", r"hiat\w*", r"triftong\w*", r"silab\w*", r"sunet\w*", r"semivocal\w*"],
        "Regula de aur a silabei: o silabă are O SINGURĂ VOCALĂ plină! 🟡\n\n• Desparte cuvântul bătând din palme: soa-re.\n• Dacă două sunete vocale rămân în aceeași silabă ➡️ DIFTONG (soa-).\n• Dacă două vocale se despart în silabe diferite ➡️ HIAT (po-e-zi-e).",
        ["Cum se desparte cuvântul tău în silabe?", "Unde pică sunetele vocale: în aceeași silabă sau în silabe vecine?"],
        "Bate din palme la fiecare silabă! Ritmul te va ajuta să auzi despărțirea.",
    ),
    _topic(
        [r"epitet\w*", r"metafor\w*", r"personificar\w*", r"figur\w* de stil", r"figuri\w*"],
        "Figurile de stil sunt culorile textului literar! 🎨\n\n• EPITET: Un adjectiv neobișnuit (ex: «soare blând» - soarele are suflet bun).\n• PERSONIFICARE: Când un lucru face ce face un om (ex: «vântul plânge»).\n• METAFORĂ: O comparație fără cuvântul «ca» (ex: luna este «regina nopții»).",
        ["Cuvântul descrie o însușire (epitet) sau o acțiune omenească (personificare)?", "Apare cuvântul «ca» sau comparația este ascunsă?"],
        "Închide ochii o secundă și imaginează-ți tabloul. Ce simți când citești expresia?",
    ),
    _topic(
        [r"compuner\w*", r"redactar\w*", r"subiectul (2|ii|al doilea)", r"naratiun\w*", r"150 de cuvinte",
         r"eseu\w*", r"text(ul)? narativ"],
        "Să organizăm compunerea fără stres, în 3 căsuțe mentale: 📦\n\n1. INTRODUCERE (Cine? Unde? Când?)\n«Într-o zi însorită, eram cu cățelul meu în parc...»\n\n2. CUPRINS (Ce s-a întâmplat? Ce problemă a apărut?)\nPovestește aventura pe scurt și adaugă 2 detalii despre cum arăta locul.\n\n3. ÎNCHEIERE (Cum s-a terminat? Ce ai simțit?)\n«Am învățat că prietenia este cea mai valoroasă...»",
        ["Care este personajul tău principal și unde are loc întâmplarea?", "Ce mic obstacol sau surpriză apare în mijlocul acțiunii?"],
        "Scrie mai întâi ideile pe scurt, ca pe o listă de cumpărături. Apoi le unim în propoziții!",
    ),
    _topic(
        [r"verb\w*", r"predicat\w*", r"indicativ\w*", r"conjunctiv\w*", r"conditional\w*", r"imperativ\w*",
         r"infinitiv\w*", r"gerunzi\w*", r"participi\w*", r"supin\w*", r"moduri\w*", r"timpuri\w*"],
        "Verbul arată ce face cineva sau ce se întâmplă. 🏃\n\n• Întrebarea cheie: Ce face? (ex: «Elevul citește.»)\n• Moduri personale: indicativ, conjunctiv, condițional-optativ, imperativ.\n• Moduri nepersonale: infinitiv, gerunziu, participiu, supin.\n• Predicat verbal = verb la mod personal. Predicat nominal = «a fi» + nume predicativ.",
        ["Ce acțiune găsești în propoziția ta?", "Verbul are o persoană (eu, tu, el) sau nu?"],
        "Caută mai întâi acțiunea. Restul vine pas cu pas!",
    ),
    _topic(
        [r"adjectiv\w*", r"grad\w* de comparatie", r"superlativ\w*", r"comparativ\w*", r"pozitiv\w*"],
        "Adjectivul spune CUM este cineva sau ceva. 🎨\n\n• Întrebarea cheie: Ce fel de? (ex: «floare frumoasă»)\n• Gradele de comparație:\n  – pozitiv: frumos\n  – comparativ: mai frumos / la fel de frumos\n  – superlativ: cel mai frumos / foarte frumos",
        ["Ce fel de este lucrul despre care vorbești?", "Apare «mai», «cel mai» sau «foarte» înaintea cuvântului?"],
        "Imaginează-ți obiectul și descrie-l cu un singur cuvânt!",
    ),
    _topic(
        [r"pronum\w*", r"posesiv\w*", r"demonstrativ\w*", r"reflexiv\w*"],
        "Pronumele ține locul unui nume, ca să nu îl repetăm. 🔁\n\n• Personal: eu, tu, el, ea, noi, voi, ei, ele.\n• Reflexiv: mă, te, se, își (acțiunea se întoarce la cel care o face).\n• Posesiv: al meu, a ta, ai lui (arată al cui este).\n• Demonstrativ: acesta, acela, același (arată ceva).",
        ["Ce nume înlocuiește pronumele din propoziția ta?", "Arată cine face, al cui este sau ce anume?"],
        "Înlocuiește pronumele cu numele lui. Dacă propoziția are sens, ai găsit pronumele!",
    ),
    _topic(
        [r"sintax\w*", r"subiect(ul|ului|e|i)?", r"complement\w*", r"atribut\w*", r"parti(le)? de propozitie",
         r"parte de propozitie"],
        "Sintaxa ne arată ce rol are fiecare cuvânt în propoziție. 🧩\n\n• Subiect: Cine? Ce? face acțiunea.\n• Predicat: Ce face? / Ce este?\n• Atribut: Care? Ce fel de? (stă lângă un substantiv)\n• Complement: Pe cine? Cui? Unde? Când? Cum? (stă lângă verb)",
        ["Care este verbul-predicat din propoziția ta?", "Ce întrebare pui de la verb către cuvântul tău?"],
        "Pornește mereu de la predicat. De acolo pui întrebările!",
    ),
    _topic(
        [r"ortograf\w*", r"cratim\w*", r"punctuati\w*", r"virgul\w*", r"scriere\w*", r"scrie corect",
         r"se scrie", r"sau s a", r"s a sau"],
        "Ortografia te ajută să scrii fără greșeli. ✏️\n\n• Cratima leagă două cuvinte rostite împreună: «s-a dus», «mi-a spus», «într-o».\n• Truc: desparte în gând! «s-a» = «se + a» (s-a dus), «sa» = a ei (casa sa).\n• Virgula NU se pune între subiect și predicat.\n• Virgula se pune la adresare: «Ana, vino!»",
        ["Poți spune cele două cuvinte separat?", "Este o adresare către cineva?"],
        "Citește cu voce tare. Pauzele te ajută să găsești virgula!",
    ),
    _topic(
        [r"nonliterar\w*", r"non literar\w*", r"argument\w*", r"text(ul)? informativ\w*", r"afis\w*",
         r"reclam\w*", r"idee(a)? principal\w*", r"text(ul)? argumentativ"],
        "Textul nonliterar ne informează despre lumea reală. 📰\n\n• Exemple: articol, afiș, reclamă, instrucțiuni.\n• Caută ideea principală: despre ce este tot textul, într-o propoziție.\n• Un text argumentativ are: opinie ➡️ 2 argumente ➡️ concluzie.",
        ["Care este scopul textului: să informeze sau să convingă?", "Ce cuvânt se repetă cel mai des în text?"],
        "Subliniază un singur cuvânt-cheie pe fiecare paragraf. Ideea principală apare singură!",
    ),
]


def _ground_in_lesson(message: str, lesson):
    """Pick the lesson chunk that best matches the question (offline grounding for `context_id`)."""
    chunks = lesson.chunks or []
    if not chunks:
        return None
    asked = {w for w in Guardrails.flatten(message).split() if len(w) > 3}

    def overlap(chunk):
        text = Guardrails.flatten(" ".join([chunk.get("title", ""), chunk.get("content", ""),
                                            *chunk.get("highlight_keywords", [])]))
        return sum(1 for w in asked if w[:5] in text)

    best = max(chunks, key=overlap)
    if overlap(best) == 0:
        best = chunks[0]
    questions = ["Ce parte din această explicație ți se pare cea mai grea?"]
    quiz = best.get("quick_quiz") or {}
    if quiz.get("question"):
        q = quiz["question"].rstrip()
        questions.append(f"Încearcă singur: {q}" if q.endswith("?") else f"Încearcă singur: {q}?")
    return AIAssistantResponse(
        reply=dyslexia_format(f"Din lecția «{lesson.title}» – {best.get('title', '')}:\n{best.get('content', '')}"),
        guiding_questions=questions,
        encouragement="Ascultă fragmentul cu butonul audio, apoi încearcă exercițiul. Ești pe drumul cel bun!",
    )


class AITutorService:

    @staticmethod
    def answer_with_llm(
        request: AIAssistantRequest,
        lesson=None
    ) -> AIAssistantResponse:

        if ai_enabled():

            # Validate input before calling AI or using fallback
            try:

                message = Guardrails.validate_input(
                    request.message
                )

            except ValueError:

                return AIAssistantResponse(
                    reply="Introdu o întrebare validă și mai scurtă.",
                    guiding_questions=[],
                    encouragement="Poți încerca din nou."
                )

            # Preserve guardrails even when the provider is unavailable
            if Guardrails.requests_direct_answer(message):

                return AIAssistantResponse(
                    **Guardrails.guided_response()
                )

            if LLMClient.configured_provider():

                try:

                    client = LLMClient()

                    result = client.generate_response(
                        message=message,
                        session_id=request.session_id,
                        history=[t.model_dump() for t in request.history],
                        lesson_context=lesson_context_text(lesson) or None
                    )

                    if result != LLMClient.fallback_response():

                        result["reply"] = dyslexia_format(result["reply"])
                        return AIAssistantResponse(**result)

                except Exception as error:

                    logger.warning(
                        "AI service failed: %s",
                        type(error).__name__
                    )

        # Local tutor remains available without any LLM provider
        return AITutorService.answer_query(request, lesson)

    @staticmethod
    def answer_query(
        request: AIAssistantRequest,
        lesson=None
    ) -> AIAssistantResponse:

        flat = Guardrails.flatten(request.message)

        # 1. Direct answer requests (diacritic-insensitive, paraphrases)
        if Guardrails.requests_direct_answer(request.message):

            return AIAssistantResponse(
                reply="Sunt aici să te ajut să înțelegi tu singur pas cu pas, nu să îți dau răspunsul direct! 😊\n\nHai să începem simplu: ce crezi că îți cere exercițiul?",
                guiding_questions=[
                    "Care este primul indiciu din text?",
                    "Ce parte de vorbire sau regulă crezi că se aplică aici?"
                ],
                encouragement="Ai toată capacitatea să rezolvi asta! Facem un pas mic împreună."
            )

        # 2. Known syllabus topics
        for pattern, response in TOPICS:
            if pattern.search(flat):
                return response.model_copy(deep=True)

        # 3. Grounded in the lesson the student is reading (context_id)
        if lesson is not None:
            grounded = _ground_in_lesson(request.message, lesson)
            if grounded:
                return grounded

        # 4. Default Socratic response
        return AIAssistantResponse(
            reply=f"Te ascult cu drag! Ai întrebat despre: «{request.message}».\n\nHai să desfacem această problemă în bucăți mai mici, ca pe un puzzle: ce parte ți se pare cea mai neclară?",
            guiding_questions=[
                "Este o întrebare despre textul literar sau despre gramatică?",
                "Ai încercat să asculți textul cu butonul audio înainte de a răspunde?"
            ],
            encouragement="Suntem o echipă! Împreună o să stăpânești materia pentru Evaluarea Națională."
        )
