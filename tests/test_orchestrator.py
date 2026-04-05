"""Tests for the Orchestrator."""
import pytest

from src.agents.echo_agent import EchoAgent
from src.agents.registry import AgentRegistry
from src.orchestrator import Orchestrator, _MAX_HISTORY_TURNS


def _make_orchestrator() -> Orchestrator:
    reg = AgentRegistry(default_agent_name="echo")
    reg.register(EchoAgent())
    return Orchestrator(reg)


@pytest.mark.asyncio
async def test_handle_message_returns_reply():
    orch = _make_orchestrator()
    reply = await orch.handle_message(1, "alice", 10, "hello")
    assert reply == "Echo: hello"


@pytest.mark.asyncio
async def test_history_is_accumulated():
    orch = _make_orchestrator()
    await orch.handle_message(1, "alice", 10, "first")
    await orch.handle_message(1, "alice", 10, "second")
    history = orch.get_history(1)
    assert len(history) == 4  # 2 turns × 2 entries each
    assert history[0] == {"role": "user", "content": "first"}
    assert history[1] == {"role": "assistant", "content": "Echo: first"}


@pytest.mark.asyncio
async def test_clear_history():
    orch = _make_orchestrator()
    await orch.handle_message(1, "alice", 10, "hello")
    orch.clear_history(1)
    assert orch.get_history(1) == []


@pytest.mark.asyncio
async def test_history_trimmed_at_max():
    orch = _make_orchestrator()
    # Send more messages than the max turns limit.
    for i in range(_MAX_HISTORY_TURNS + 5):
        await orch.handle_message(1, "alice", 10, f"msg {i}")
    history = orch.get_history(1)
    assert len(history) <= _MAX_HISTORY_TURNS * 2


@pytest.mark.asyncio
async def test_no_agent_returns_warning():
    reg = AgentRegistry()  # empty – no agents registered
    orch = Orchestrator(reg)
    reply = await orch.handle_message(1, "alice", 10, "help")
    assert "No agent" in reply or "⚠️" in reply


@pytest.mark.asyncio
async def test_different_users_have_separate_histories():
    orch = _make_orchestrator()
    await orch.handle_message(1, "alice", 10, "message from alice")
    await orch.handle_message(2, "bob", 20, "message from bob")
    alice_history = orch.get_history(1)
    bob_history = orch.get_history(2)
    assert alice_history[0]["content"] == "message from alice"
    assert bob_history[0]["content"] == "message from bob"
