"""Orchestrator: mediates between the Telegram bot and the agent registry."""
import logging
from collections import defaultdict

from .agents.base_agent import AgentContext
from .agents.registry import AgentRegistry

logger = logging.getLogger(__name__)

# Maximum number of turns to keep in per-user conversation history.
_MAX_HISTORY_TURNS = 20


class Orchestrator:
    """Routes incoming Telegram messages to the appropriate agent.

    The orchestrator keeps a per-user conversation history so agents that
    support multi-turn dialogue (e.g. the OpenAI agent) receive proper
    context.
    """

    def __init__(self, registry: AgentRegistry) -> None:
        self._registry = registry
        # conversation_history[user_id] holds a list of {"role": ..., "content": ...} dicts.
        self._history: dict[int, list[dict]] = defaultdict(list)

    async def handle_message(
        self,
        user_id: int,
        username: str,
        chat_id: int,
        message_text: str,
    ) -> str:
        """Route a message to the correct agent and return the reply.

        Args:
            user_id: Telegram user ID.
            username: Telegram username (may be empty).
            chat_id: Telegram chat ID.
            message_text: Plain-text content of the incoming message.

        Returns:
            The agent's reply as a plain string.
        """
        history = self._history[user_id]

        context = AgentContext(
            user_id=user_id,
            username=username,
            chat_id=chat_id,
            message_text=message_text,
            conversation_history=list(history),
        )

        agent = self._registry.resolve(context)
        if agent is None:
            logger.error("No agent available to handle message from user %d", user_id)
            return "⚠️ No agent is available to handle your request."

        logger.info("Routing message from user %d to agent %r", user_id, agent.name)

        response = await agent.handle(context)

        # Update conversation history (user turn + assistant turn).
        history.append({"role": "user", "content": message_text})
        history.append({"role": "assistant", "content": response})

        # Trim history to the last _MAX_HISTORY_TURNS turns (each turn = 2 entries).
        max_entries = _MAX_HISTORY_TURNS * 2
        if len(history) > max_entries:
            self._history[user_id] = history[-max_entries:]

        return response

    def clear_history(self, user_id: int) -> None:
        """Clear the conversation history for a specific user."""
        self._history.pop(user_id, None)
        logger.debug("Cleared history for user %d", user_id)

    def get_history(self, user_id: int) -> list[dict]:
        """Return a copy of the conversation history for a user."""
        return list(self._history.get(user_id, []))
