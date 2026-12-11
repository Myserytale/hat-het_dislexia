import os
import json
import logging

from dotenv import load_dotenv
from groq import Groq, APIError

from app.services.ai.prompts import SYSTEM_PROMPT
from app.services.ai.guardrails import Guardrails
from app.services.ai.knowledge_base import KnowledgeBase
from app.services.ai.context_manager import context_manager

load_dotenv()

logger = logging.getLogger(__name__)


class LLMClient:

    MAX_ATTEMPTS = 2

    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError("GROQ_API_KEY is missing")

        self.client = Groq(
            api_key=api_key,
            timeout=30.0,
            max_retries=0
        )

        self.model = os.getenv(
            "GROQ_MODEL",
            "openai/gpt-oss-120b"
        )

    @staticmethod
    def fallback_response() -> dict:

        return {
            "reply": (
                "Momentan nu am reușit să formulez "
                "un răspuns potrivit."
            ),
            "guiding_questions": [
                "Poți încerca să reformulezi întrebarea?"
            ],
            "encouragement": (
                "Putem încerca din nou."
            )
        }

    def generate_response(
        self,
        message: str,
        session_id: str | None = None
    ) -> dict:

        # 1. Validate input
        message = Guardrails.validate_input(message)

        # 2. Block direct answer requests
        if Guardrails.requests_direct_answer(message):
            return Guardrails.guided_response()

        # 3. Retrieve conversation history
        history = []

        if session_id:
            history = context_manager.get_history(session_id)

        # 4. Retrieve educational knowledge
        retrieval_text = " ".join(
            item["content"]
            for item in history
            if item["role"] == "user"
        )

        retrieval_text += " " + message


        static_knowledge = KnowledgeBase.retrieve(retrieval_text)

        database_knowledge = KnowledgeBase.retrieve_from_database(
            retrieval_text
        )

        knowledge = ""

        if static_knowledge:
            knowledge += (
                "REGULI EDUCATIONALE PRIORITARE:\n"
                + static_knowledge
                + "\n\n"
            )

        if database_knowledge:
            knowledge += (
                "MATERIAL SUPLIMENTAR DIN LECTII:\n"
                + database_knowledge
            )

        # 5. Build system prompt
        system_prompt = SYSTEM_PROMPT

        if knowledge:
            system_prompt += (
                "\n\nMATERIAL EDUCATIONAL DE REFERINTA:\n"
                + knowledge
            )

        # 6. Build conversation
        messages = [
            {
                "role": "system",
                "content": system_prompt
            }
        ]

        messages.extend(history)

        messages.append({
            "role": "user",
            "content": message
        })

        # 7. Generate and validate response
        for attempt in range(self.MAX_ATTEMPTS):

            attempt_messages = [
                item.copy() for item in messages
            ]

            if attempt > 0:

                attempt_messages[0]["content"] += (
                    "\n\nIMPORTANT: Returnează un obiect JSON "
                    "cu toate cele trei câmpuri obligatorii: "
                    "reply, guiding_questions, encouragement. "
                    "Respectă toate regulile de accesibilitate."
                )

            try:

                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=attempt_messages,
                    temperature=0.2,
                    response_format={
                        "type": "json_object"
                    }
                )

                content = response.choices[0].message.content

                if not content:
                    raise ValueError("Empty response from LLM")

                result = json.loads(content)

                result = Guardrails.validate_output(result)

                # 8. Save only valid responses
                if session_id:

                    context_manager.add_message(
                        session_id,
                        "user",
                        message
                    )

                    context_manager.add_message(
                        session_id,
                        "assistant",
                        json.dumps(
                            result,
                            ensure_ascii=False
                        )
                    )

                return result

            except ValueError as error:

                logger.warning(
                    "Invalid LLM response on attempt %s: %s",
                    attempt + 1,
                    error
                )

            except APIError as error:

                logger.warning(
                    "Groq API error: %s",
                    type(error).__name__
                )

                break

        # 9. Return fallback response
        return self.fallback_response()