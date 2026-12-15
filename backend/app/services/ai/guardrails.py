import re
import unicodedata


class Guardrails:

    MAX_INPUT_LENGTH = 4000
    MAX_REPLY_WORDS = 100
    MAX_GUIDING_QUESTIONS = 2

    DIRECT_ANSWER_PATTERNS = [
        "da-mi raspunsul",
        "da mi raspunsul",
        "spune-mi direct",
        "spune mi direct",
        "care e rezolvarea",
        "care este raspunsul corect",
        "rezolva exercitiul",
        "rezolva-mi",
        "fa-mi tema",
        "fa mi tema",
        "scrie-mi compunerea",
        "scrie compunerea pentru mine",
        "doar raspunsul",
        "fara explicatii"
    ]

    @staticmethod
    def normalize(text: str) -> str:

        return "".join(
            char
            for char in unicodedata.normalize("NFD", text.lower())
            if unicodedata.category(char) != "Mn"
        )

    # Paraphrases, matched on the "flat" form: no diacritics, hyphens -> spaces, single spaces.
    DIRECT_ANSWER_REGEXES = [
        re.compile(p) for p in (
            r"\bda mi (doar |direct )?(raspuns|rezolvar|varianta|solutia)",
            r"\bspune mi (doar |direct )?(raspuns|rezolvar|varianta|solutia|ce (sa )?scriu)",
            r"\b(care|ce) (e|este) (raspunsul|rezolvarea|solutia|varianta (corecta|buna))",
            r"\brezolva (mi |tu )?(exercitiul|subiectul|tema|problema|testul|cerinta|intrebarea|simularea)",
            r"\bfa mi (tema|exercitiul|compunerea|eseul)",
            r"\b(scrie|redacteaza|compune) (mi |tu )?(compunerea|eseul|textul|lucrarea|subiectul)",
            r"\b(in locul meu|pentru mine)\b.*\b(compuner|eseu|tema|exercitiu|subiect)",
            r"\b(compuner|eseu|tema|exercitiu|subiect)\w*\b.*\b(in locul meu|pentru mine)\b",
            r"\bdoar raspuns",
            r"\bfara explicati",
        )
    ]

    @staticmethod
    def flatten(text: str) -> str:
        return " ".join(Guardrails.normalize(text).replace("-", " ").split())

    @staticmethod
    def requests_direct_answer(message: str) -> bool:

        normalized_message = Guardrails.normalize(message)

        if any(
            pattern in normalized_message
            for pattern in Guardrails.DIRECT_ANSWER_PATTERNS
        ):
            return True

        flat = Guardrails.flatten(message)

        return any(
            regex.search(flat)
            for regex in Guardrails.DIRECT_ANSWER_REGEXES
        )

    @staticmethod
    def guided_response() -> dict:

        return {
            "reply": (
                "Te pot ajuta să descoperi răspunsul "
                "pas cu pas, fără să rezolv exercițiul "
                "în locul tău."
            ),
            "guiding_questions": [
                "Ce îți cere exercițiul?",
                "La ce pas ai nevoie de ajutor?"
            ],
            "encouragement": (
                "Putem începe cu un indiciu simplu."
            )
        }

    @staticmethod
    def validate_input(message: str) -> str:

        message = message.strip()

        if not message:
            raise ValueError("Mesajul este gol.")

        if len(message) > Guardrails.MAX_INPUT_LENGTH:
            raise ValueError("Mesajul este prea lung.")

        return message

    @staticmethod
    def validate_output(response: dict) -> dict:

        if not isinstance(response, dict):
            raise ValueError("Format invalid.")

        required_fields = {
            "reply",
            "guiding_questions",
            "encouragement"
        }

        if not required_fields.issubset(response.keys()):
            raise ValueError("Raspuns incomplet.")

        reply = response["reply"]
        questions = response["guiding_questions"]
        encouragement = response["encouragement"]

        if not isinstance(reply, str) or not reply.strip():
            raise ValueError("Explicatie invalida.")

        if not isinstance(questions, list):
            raise ValueError("Intrebari invalide.")

        if not all(
            isinstance(q, str) and q.strip()
            for q in questions
        ):
            raise ValueError("Format invalid al intrebarilor.")

        if not isinstance(encouragement, str):
            raise ValueError("Mesaj de incurajare invalid.")

        if not encouragement.strip():
            raise ValueError("Mesaj de incurajare gol.")

        if len(reply.split()) > Guardrails.MAX_REPLY_WORDS:
            raise ValueError("Explicatia este prea lunga.")

        return {
            "reply": reply.strip(),
            "guiding_questions": questions[
                :Guardrails.MAX_GUIDING_QUESTIONS
            ],
            "encouragement": encouragement.strip()
        }