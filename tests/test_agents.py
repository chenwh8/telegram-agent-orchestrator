"""Tests for individual agents."""
import pytest

from src.agents.base_agent import AgentContext
from src.agents.echo_agent import EchoAgent
from src.agents.openai_agent import OpenAIAgent


def _ctx(text: str = "hello") -> AgentContext:
    return AgentContext(
        user_id=1,
        username="tester",
        chat_id=100,
        message_text=text,
        conversation_history=[],
    )


# ---------------------------------------------------------------------------
# EchoAgent
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_echo_agent_returns_echo():
    agent = EchoAgent()
    response = await agent.handle(_ctx("hi there"))
    assert response == "Echo: hi there"


@pytest.mark.asyncio
async def test_echo_agent_can_handle_any():
    agent = EchoAgent()
    assert agent.can_handle(_ctx("anything"))


def test_echo_agent_name():
    assert EchoAgent.name == "echo"


# ---------------------------------------------------------------------------
# OpenAIAgent
# ---------------------------------------------------------------------------

def test_openai_agent_from_config_none_when_no_key():
    agent = OpenAIAgent.from_config(api_key=None)
    assert agent is None


def test_openai_agent_from_config_creates_instance():
    agent = OpenAIAgent.from_config(api_key="sk-test", model="gpt-4o-mini")
    assert isinstance(agent, OpenAIAgent)
    assert agent.name == "openai"


@pytest.mark.asyncio
async def test_openai_agent_handles_import_error(monkeypatch):
    """If the openai package is not installed, the agent should return a warning."""
    import builtins
    real_import = builtins.__import__

    def mock_import(name, *args, **kwargs):
        if name == "openai":
            raise ImportError("No module named 'openai'")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", mock_import)

    agent = OpenAIAgent(api_key="sk-fake")
    response = await agent.handle(_ctx("test"))
    assert "openai" in response.lower()
