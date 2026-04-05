"""Tests for the AgentRegistry."""
import pytest

from src.agents.base_agent import AgentContext, BaseAgent
from src.agents.echo_agent import EchoAgent
from src.agents.registry import AgentRegistry


class AlwaysHandleAgent(BaseAgent):
    name = "always"
    description = "handles everything"

    async def handle(self, context: AgentContext) -> str:
        return "always"

    def can_handle(self, context: AgentContext) -> bool:
        return True


class NeverHandleAgent(BaseAgent):
    name = "never"
    description = "handles nothing"

    async def handle(self, context: AgentContext) -> str:
        return "never"

    def can_handle(self, context: AgentContext) -> bool:
        return False


def _ctx() -> AgentContext:
    return AgentContext(
        user_id=1,
        username="u",
        chat_id=1,
        message_text="hi",
        conversation_history=[],
    )


def test_register_and_get():
    reg = AgentRegistry()
    echo = EchoAgent()
    reg.register(echo)
    assert reg.get("echo") is echo


def test_get_unknown_returns_none():
    reg = AgentRegistry()
    assert reg.get("unknown") is None


def test_available_agents():
    reg = AgentRegistry()
    reg.register(EchoAgent())
    assert "echo" in reg.available_agents


def test_resolve_always_handle_agent():
    reg = AgentRegistry()
    reg.register(AlwaysHandleAgent())
    agent = reg.resolve(_ctx())
    assert agent is not None
    assert agent.name == "always"


def test_resolve_skips_never_handle_agent():
    reg = AgentRegistry(default_agent_name="echo")
    reg.register(NeverHandleAgent())
    reg.register(EchoAgent())
    agent = reg.resolve(_ctx())
    # NeverHandleAgent.can_handle returns False, so echo should be selected.
    assert agent is not None
    assert agent.name == "echo"


def test_resolve_falls_back_to_default():
    reg = AgentRegistry(default_agent_name="echo")
    reg.register(NeverHandleAgent())
    reg.register(EchoAgent())
    agent = reg.resolve(_ctx())
    assert agent is not None
    assert agent.name == "echo"


def test_resolve_empty_registry_returns_none():
    reg = AgentRegistry()
    assert reg.resolve(_ctx()) is None


def test_overwrite_existing_agent_logs_warning(caplog):
    import logging
    reg = AgentRegistry()
    reg.register(EchoAgent())
    with caplog.at_level(logging.WARNING):
        reg.register(EchoAgent())
    assert "Overwriting" in caplog.text
