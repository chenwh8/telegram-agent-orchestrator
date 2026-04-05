"""Abstract base class for all agents."""
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class AgentContext:
    """Context passed to an agent when handling a message."""

    user_id: int
    username: str
    chat_id: int
    message_text: str
    conversation_history: list[dict]


class BaseAgent(ABC):
    """Base class that all agents must inherit from."""

    name: str = "base"
    description: str = ""

    @abstractmethod
    async def handle(self, context: AgentContext) -> str:
        """Handle a message and return a response string.

        Args:
            context: The agent context containing user and message info.

        Returns:
            A string response to send back to the user.
        """

    def can_handle(self, context: AgentContext) -> bool:  # noqa: ARG002
        """Return True if this agent can handle the given context.

        Override this in subclasses to add routing logic.
        By default, every agent claims it can handle any message.
        """
        return True
