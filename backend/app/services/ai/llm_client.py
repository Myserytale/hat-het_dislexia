import os
import json
import logging
from types import SimpleNamespace

import httpx
from dotenv import load_dotenv
from groq import Groq, APIError

from app.services.ai.prompts import SYSTEM_PROMPT
from app.services.ai.guardrails import Guardrails
from app.services.ai.knowledge_base import KnowledgeBase
from app.services.ai.context_manager import context_manager

load_dotenv()

logger = logging.getLogger(__name__)


# OpenAI and Gemini both speak the OpenAI chat-completions protocol
# (Gemini via its OpenAI-compatible endpoint), so one small httpx adapter serves both.
HTTP_PROVIDERS = {
    "openai": {
        "key_env": "OPENAI_API_KEY",
        "model_env": "OPENAI_MODEL",
        "default_model": "gpt-4o-mini",
        "base_url": "https://api.openai.com/v1",
    },
    "gemini": {
        "key_env": "GEMINI_API_KEY",
        "model_env": "GEMINI_MODEL",
        "default_model": "gemini-2.0-flash",
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
    },
}

PROVIDER_KEYS = {"groq": "GROQ_API_KEY", **{name: cfg["key_env"] for name, cfg in HTTP_PROVIDERS.items()}}

REQUEST_TIMEOUT_SECONDS = float(os.getenv("AI_TIMEOUT_SECONDS", "20"))
MAX_HISTORY_MESSAGES = 8


class ProviderError(Exception):
    """Network / HTTP / rate-limit failure of an LLM provider (triggers the offline fallback)."""


class OpenAICompatibleClient:
    """Minimal `client.chat.completions.create(...)` over httpx, mirroring the Groq SDK shape."""

    def __init__(self, base_url: str, api_key: str, timeout: float):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._create))

    def _create(self, model, messages, temperature=0.2, response_format=None):
        payload = {"model": model, "messages": messages, "temperature": temperature}
        if response_format:
            payload["response_format"] = response_format
        try:
            with httpx.Client(timeout=self.timeout) as http:
                res = http.post(
                    f"{self.base_url}/chat/completions",
                    json=payload,
                    headers={"Authorization": f"Bearer {self.api_key}"},
                )
                res.raise_for_status()
                data = res.json()
        except (httpx.HTTPError, ValueError) as error:
            raise ProviderError(type(error).__name__) from error
        try:
            content = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as error:
            raise ProviderError("Malformed provider response") from error
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))])


class LLMClient:

    MAX_ATTEMPTS = 2

    @staticmethod
    def configured_provider():
        """`AI_PROVIDER` if set (groq/openai/gemini), else the first provider with an API key, else None."""
        explicit = os.getenv("AI_PROVIDER", "").strip().lower()
        if explicit in PROVIDER_KEYS:
            return explicit if os.getenv(PROVIDER_KEYS[explicit]) else None
        for name, key_env in PROVIDER_KEYS.items():
            if os.getenv(key_env):
                return name
        return None

    def __init__(self, provider: str | None = None):
        self.provider = provider or self.configured_provider() or "groq"

        if self.provider in HTTP_PROVIDERS:
            cfg = HTTP_PROVIDERS[self.provider]
            api_key = os.getenv(cfg["key_env"])
            if not api_key:
                raise ValueError(f"{cfg['key_env']} is missing")
            self.client = OpenAICompatibleClient(cfg["base_url"], api_key, REQUEST_TIMEOUT_SECONDS)
            self.model = os.getenv(cfg["model_env"], cfg["default_model"])
            return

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

    def complete_json(self, system_prompt: str, user_message: str) -> dict:
        """One JSON-mode completion (used by the post-exam essay coach). Raises on any failure."""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                temperature=0.2,
                response_format={"type": "json_object"},
            )
        except (APIError, ProviderError) as error:
            raise ProviderError(type(error).__name__) from error
        result = json.loads(response.choices[0].message.content or "")
        if not isinstance(result, dict):
            raise ValueError("Format invalid.")
        return result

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
        session_id: str | None = None,
        history: list | None = None,
        lesson_context: str | None = None
    ) -> dict:

        # 1. Validate input
        message = Guardrails.validate_input(message)

        # 2. Block direct answer requests
        if Guardrails.requests_direct_answer(message):
            return Guardrails.guided_response()

        # 3. Retrieve conversation history
        # Client-sent history (stateless, survives server restarts) wins over the server session store.
        if history:
            history = [
                {"role": turn["role"], "content": turn["content"]}
                for turn in history
                if turn.get("role") in ("user", "assistant") and turn.get("content")
            ][-MAX_HISTORY_MESSAGES:]
        else:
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

        if lesson_context:
            knowledge += (
                "LECTIA PE CARE O STUDIAZA ELEVUL ACUM "
                "(foloseste-o ca sursa principala):\n"
                + lesson_context
                + "\n\n"
            )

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

            except (APIError, ProviderError) as error:

                logger.warning(
                    "%s API error: %s",
                    self.provider,
                    type(error).__name__
                )

                break

        # 9. Return fallback response
        return self.fallback_response()