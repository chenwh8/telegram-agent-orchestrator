"""Agent registry: maps names to agent instances and resolves routing."""
import logging
from typing import Optional

from .base_agent import AgentContext, BaseAgent

logger = logging.getLogger(__name__)


class AgentRegistry:
    """Central registry that holds all available agents.

    Agents are registered by name.  When a message arrives the registry
    picks the best agent using the following priority:
    1. Any agent whose ``can_handle`` method returns ``True`` (in
       registration order).
    2. The explicitly configured default agent.
    3. The first registered agent.
    """

    def __init__(self, default_agent_name: str = "echo") -> None:
        self._agents: dict[str, BaseAgent] = {}
        self._default_agent_name = default_agent_name

    def register(self, agent: BaseAgent) -> None:
        """Register an agent under its ``name`` attribute."""
        if agent.name in self._agents:
            logger.warning("Overwriting existing agent %r", agent.name)
        self._agents[agent.name] = agent
        logger.debug("Registered agent %r", agent.name)

    def get(self, name: str) -> Optional[BaseAgent]:
        """Return the agent with the given name, or None."""
        return self._agents.get(name)

    def resolve(self, context: AgentContext) -> Optional[BaseAgent]:
        """Select the best agent for the given context.

        Resolution order:
        1. Walk registered agents (in insertion order); return the first
           whose ``can_handle`` returns ``True``.
        2. Fall back to the configured default agent by name.
        3. Fall back to the first registered agent.
        """
        for agent in self._agents.values():
            if agent.can_handle(context):
                return agent

        if self._default_agent_name in self._agents:
            return self._agents[self._default_agent_name]

        if self._agents:
            return next(iter(self._agents.values()))

        return None

    @property
    def available_agents(self) -> list[str]:
        """Return a list of registered agent names."""
        return list(self._agents.keys())
