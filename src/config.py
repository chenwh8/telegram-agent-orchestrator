"""Configuration management for the Telegram Agent Orchestrator."""
import os
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Config:
    """Application configuration loaded from environment variables."""

    telegram_token: str = field(default_factory=lambda: os.environ.get("TELEGRAM_TOKEN", ""))
    openai_api_key: Optional[str] = field(default_factory=lambda: os.environ.get("OPENAI_API_KEY"))
    openai_model: str = field(default_factory=lambda: os.environ.get("OPENAI_MODEL", "gpt-4o-mini"))
    default_agent: str = field(default_factory=lambda: os.environ.get("DEFAULT_AGENT", "openai"))
    log_level: str = field(default_factory=lambda: os.environ.get("LOG_LEVEL", "INFO"))
    allowed_user_ids: list[int] = field(default_factory=list)
    max_message_length: int = field(
        default_factory=lambda: int(os.environ.get("MAX_MESSAGE_LENGTH", "4096"))
    )

    def __post_init__(self) -> None:
        raw_ids = os.environ.get("ALLOWED_USER_IDS", "")
        if raw_ids:
            self.allowed_user_ids = [
                int(uid.strip()) for uid in raw_ids.split(",") if uid.strip().isdigit()
            ]

    def validate(self) -> None:
        """Raise ValueError if required configuration is missing."""
        if not self.telegram_token:
            raise ValueError(
                "TELEGRAM_TOKEN environment variable is required. "
                "Set it to your Telegram bot token from @BotFather."
            )


def load_config() -> Config:
    """Load and validate configuration from environment."""
    config = Config()
    config.validate()
    return config
