# Telegram Agent Orchestrator

A Telegram bot that **routes incoming messages to the most appropriate AI agent** using a pluggable orchestration layer.

---

## Features

- **Agent registry** – register any number of agents; the orchestrator selects the best one for each message.
- **Built-in agents**
  - `openai` – general-purpose conversational agent powered by OpenAI Chat Completions (multi-turn, per-user history).
  - `echo` – mirrors messages back; useful as a fallback when no API key is configured.
- **Per-user conversation history** – agents that support multi-turn dialogue receive full context automatically (last 20 turns).
- **Access control** – optional allow-list of Telegram user IDs.
- **Docker-ready** – single `docker-compose up` starts the bot.
- **Extensible** – add custom agents by subclassing `BaseAgent`.

---

## Project structure

```
telegram-agent-orchestrator/
├── src/
│   ├── agents/
│   │   ├── base_agent.py      # Abstract base class for agents
│   │   ├── echo_agent.py      # Simple echo agent
│   │   ├── openai_agent.py    # OpenAI-powered agent
│   │   └── registry.py        # Agent registry & routing
│   ├── bot.py                 # Telegram bot handler (python-telegram-bot)
│   ├── config.py              # Configuration from environment variables
│   ├── main.py                # Entry point
│   └── orchestrator.py        # Orchestration logic
├── tests/
│   ├── test_agents.py
│   ├── test_config.py
│   ├── test_orchestrator.py
│   └── test_registry.py
├── .env.example
├── docker-compose.yml
├── Dockerfile
├── pytest.ini
└── requirements.txt
```

---

## Quick start

### 1. Get a Telegram bot token

Talk to [@BotFather](https://t.me/BotFather) on Telegram and create a new bot.  Copy the token.

### 2. Configure environment variables

```bash
cp .env.example .env
# Edit .env and set at least TELEGRAM_TOKEN
```

### 3a. Run locally

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m src.main
```

### 3b. Run with Docker

```bash
docker-compose up --build
```

---

## Configuration

| Variable | Required | Default | Description |
|---|---|---|---|
| `TELEGRAM_TOKEN` | ✅ | — | Bot token from @BotFather |
| `OPENAI_API_KEY` | — | — | OpenAI API key (omit to use echo agent) |
| `OPENAI_MODEL` | — | `gpt-4o-mini` | OpenAI model name |
| `DEFAULT_AGENT` | — | `openai` | Agent to use when none explicitly matches |
| `LOG_LEVEL` | — | `INFO` | `DEBUG` / `INFO` / `WARNING` / `ERROR` |
| `ALLOWED_USER_IDS` | — | *(all)* | Comma-separated Telegram user IDs |
| `MAX_MESSAGE_LENGTH` | — | `4096` | Maximum characters per message |

---

## Adding a custom agent

```python
from src.agents.base_agent import AgentContext, BaseAgent

class MyAgent(BaseAgent):
    name = "my_agent"
    description = "Does something special."

    def can_handle(self, context: AgentContext) -> bool:
        return context.message_text.startswith("/special")

    async def handle(self, context: AgentContext) -> str:
        return f"Handled by MyAgent: {context.message_text}"
```

Then register it in `src/main.py`:

```python
registry.register(MyAgent())
```

---

## Running tests

```bash
pip install -r requirements.txt
pytest
```

---

## Bot commands

| Command | Description |
|---|---|
| `/start` | Welcome message & instructions |
| `/help` | Same as `/start` |
| `/clear` | Clear your conversation history |
| `/agents` | List available agents |

