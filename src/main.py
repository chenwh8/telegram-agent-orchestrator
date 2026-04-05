"""Entry point for the Telegram Agent Orchestrator."""
import logging
import sys

from .agents.echo_agent import EchoAgent
from .agents.openai_agent import OpenAIAgent
from .agents.registry import AgentRegistry
from .bot import run_bot
from .config import load_config
from .orchestrator import Orchestrator


def setup_logging(level: str) -> None:
    logging.basicConfig(
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        level=getattr(logging, level.upper(), logging.INFO),
        stream=sys.stdout,
    )
    # Suppress noisy library loggers.
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("telegram").setLevel(logging.WARNING)


def build_registry(config) -> AgentRegistry:  # type: ignore[no-untyped-def]
    """Construct and populate the agent registry from the given config."""
    registry = AgentRegistry(default_agent_name=config.default_agent)

    openai_agent = OpenAIAgent.from_config(config.openai_api_key, config.openai_model)
    if openai_agent:
        registry.register(openai_agent)

    # Always register the echo agent as a fallback.
    registry.register(EchoAgent())

    return registry


def main() -> None:
    """Application entry point."""
    try:
        config = load_config()
    except ValueError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        sys.exit(1)

    setup_logging(config.log_level)
    logger = logging.getLogger(__name__)
    logger.info("Telegram Agent Orchestrator starting …")

    registry = build_registry(config)
    orchestrator = Orchestrator(registry)

    run_bot(config, orchestrator)


if __name__ == "__main__":
    main()
