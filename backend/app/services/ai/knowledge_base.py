import unicodedata

from app.core.database import SessionLocal
from app.models.entities import LessonModel


KNOWLEDGE_BASE = [
    {
        "topic": "Diftong",
        "keywords": ["diftong", "diftongi"],
        "content": (
            "Diftongul este grupul format dintr-o vocală "
            "și o semivocală, pronunțate în aceeași silabă. "
            "Cele două sunete rămân distincte. "
            "În soa-re, o este semivocală, a este vocală. "
            "În iar-bă, i este semivocală, a este vocală. "
            "În cai, a este vocală, i este semivocală. "
            "Sunetele a, ă, î și â sunt întotdeauna vocale."
        )
    },
    {
        "topic": "Hiat",
        "keywords": ["hiat", "hiaturi"],
        "content": (
            "Hiatul este grupul format din două vocale "
            "alăturate, pronunțate în silabe diferite. "
            "Exemple: a-er, po-e-zi-e, fi-in-ță. "
            "Hiatul se identifică prin despărțirea în silabe, "
            "nu prin existența unei pauze în pronunțare."
        )
    },
    {
        "topic": "Triftong",
        "keywords": ["triftong", "triftongi"],
        "content": (
            "Triftongul este grupul format dintr-o vocală "
            "și două semivocale, pronunțate în aceeași silabă. "
            "Exemple: le-oai-că, cre-ioa-ne. "
            "Cele trei sunete rămân distincte."
        )
    },
    {
        "topic": "Epitet",
        "keywords": ["epitet", "epitete"],
        "content": (
            "Epitetul este figura de stil prin care se "
            "evidențiază o însușire expresivă a unui obiect, "
            "a unei ființe sau a unei acțiuni. "
            "Exemplu: dulce glas. "
            "Nu orice adjectiv este un epitet."
        )
    },
    {
        "topic": "Personificare",
        "keywords": ["personificare", "personificarea"],
        "content": (
            "Personificarea este figura de stil prin care "
            "se atribuie însușiri sau acțiuni omenești "
            "animalelor, plantelor, obiectelor "
            "sau fenomenelor naturii. "
            "Exemplu: vântul șoptește."
        )
    },
    {
        "topic": "Metafora",
        "keywords": ["metafora", "metafore"],
        "content": (
            "Metafora este figura de stil bazată pe "
            "transferul de sens între două elemente "
            "care au o trăsătură comună. "
            "Exemplu: luna este regina nopții."
        )
    },
    {
        "topic": "Compunere",
        "keywords": [
            "compunere",
            "redactare",
            "introducere",
            "cuprins",
            "incheiere"
        ],
        "content": (
            "O compunere poate fi organizată în trei părți: "
            "introducere, cuprins și încheiere. "
            "Introducerea prezintă contextul. "
            "Cuprinsul dezvoltă ideile principale. "
            "Încheierea prezintă finalul sau concluzia. "
            "Elevul trebuie să respecte cerința primită."
        )
    },
    {
        "topic": "Dativ",
        "keywords": ["dativ", "dativul"],
        "content": (
            "Cazul dativ răspunde la întrebarea Cui? "
            "Exemplu: I-am oferit Mariei o carte. "
            "Mariei este în cazul dativ. "
            "Prepozițiile la, pentru și către "
            "impun cazul acuzativ, nu dativul. "
            "Întrebarea Pentru cine? nu identifică dativul."
        )
    },
    {
        "topic": "Genul neutru",
        "keywords": ["neutru", "neutrul"],
        "content": (
            "Substantivul neutru se comportă ca masculin "
            "la singular și ca feminin la plural. "
            "Se verifică folosind un la singular "
            "și două la plural. "
            "Exemple: un creion - două creioane; "
            "un dulap - două dulapuri."
        )
    }
]


class KnowledgeBase:

    @staticmethod
    def normalize(text: str) -> str:

        text = text.lower()

        return "".join(
            char
            for char in unicodedata.normalize("NFD", text)
            if unicodedata.category(char) != "Mn"
        )

    @staticmethod
    def retrieve(message: str) -> str:

        normalized_message = KnowledgeBase.normalize(message)

        results = []

        for item in KNOWLEDGE_BASE:

            for keyword in item["keywords"]:

                normalized_keyword = KnowledgeBase.normalize(
                    keyword
                )

                if normalized_keyword in normalized_message:

                    results.append(
                        item["topic"] + ": " + item["content"]
                    )

                    break

        return "\n\n".join(results)

    @staticmethod
    def retrieve_from_database(message: str) -> str:

        normalized_message = KnowledgeBase.normalize(message)

        db = SessionLocal()

        results = []

        try:
            lessons = db.query(LessonModel).all()

            for lesson in lessons:

                keywords = [
                    lesson.title,
                    lesson.category,
                    *(lesson.tags or [])
                ]

                # Additional keywords for noun lessons
                if lesson.id == "substantivul-si-cazurile":

                    keywords.extend([
                        "nominativ",
                        "acuzativ",
                        "genitiv",
                        "dativ",
                        "vocativ",
                        "neutru",
                        "masculin",
                        "feminin",
                        "singular",
                        "plural",
                        "genul",
                        "numarul"
                    ])

                # Additional keywords for phonetics lessons
                elif lesson.id == "fonetica-diftong-triftong-hiat":

                    keywords.extend([
                        "vocala",
                        "semivocala",
                        "vocale",
                        "semivocale",
                        "silaba",
                        "silabe",
                        "sunete"
                    ])

                # Check if the lesson is relevant
                is_relevant = any(
                    KnowledgeBase.normalize(keyword)
                    in normalized_message
                    for keyword in keywords
                )

                if not is_relevant:
                    continue

                lesson_content = [
                    f"Lectie: {lesson.title}"
                ]

                # Retrieve educational chunks
                for chunk in lesson.chunks or []:

                    title = chunk.get("title", "")
                    content = chunk.get("content", "")

                    lesson_content.append(
                        f"{title}\n{content}"
                    )

                results.append(
                    "\n\n".join(lesson_content)
                )

            return "\n\n".join(results)

        finally:
            db.close()