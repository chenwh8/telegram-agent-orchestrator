"""Simple echo agent that mirrors user messages back."""
from .base_agent import AgentContext, BaseAgent


class EchoAgent(BaseAgent):
    """An agent that echoes messages back to the user.

    Useful for testing the bot infrastructure without requiring
    any external API keys.
    """

    name = "echo"
    description = "Echoes your message back to you."

    async def handle(self, context: AgentContext) -> str:
        return f"Echo: {context.message_text}"
