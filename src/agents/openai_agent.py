"""OpenAI-backed conversational agent."""
import logging
from typing import Optional

from .base_agent import AgentContext, BaseAgent

logger = logging.getLogger(__name__)


class OpenAIAgent(BaseAgent):
    """A conversational agent powered by the OpenAI Chat Completions API.

    The agent maintains per-user conversation history so the LLM has context
    across multiple messages within the same session.
    """

    name = "openai"
    description = "A general-purpose AI assistant powered by OpenAI."

    def __init__(self, api_key: str, model: str = "gpt-4o-mini") -> None:
        self._api_key = api_key
        self._model = model
        self._system_prompt = (
            "You are a helpful AI assistant integrated into a Telegram bot. "
            "Be concise, friendly, and accurate."
        )

    async def handle(self, context: AgentContext) -> str:
        try:
            from openai import AsyncOpenAI  # type: ignore[import-untyped]
        except ImportError:
            return (
                "⚠️ The OpenAI package is not installed. "
                "Run `pip install openai` to enable this agent."
            )

        client = AsyncOpenAI(api_key=self._api_key)

        messages: list[dict] = [{"role": "system", "content": self._system_prompt}]
        messages.extend(context.conversation_history)
        messages.append({"role": "user", "content": context.message_text})

        try:
            response = await client.chat.completions.create(
                model=self._model,
                messages=messages,  # type: ignore[arg-type]
                max_tokens=1024,
            )
            return response.choices[0].message.content or ""
        except Exception as exc:
            logger.exception("OpenAI API error")
            return f"⚠️ An error occurred while contacting OpenAI: {exc}"

    @classmethod
    def from_config(cls, api_key: Optional[str], model: str = "gpt-4o-mini") -> Optional["OpenAIAgent"]:
        """Create an OpenAIAgent if an API key is provided, otherwise return None."""
        if not api_key:
            return None
        return cls(api_key=api_key, model=model)
