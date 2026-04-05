"""Telegram bot handler built on python-telegram-bot."""
import logging

from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

from .config import Config
from .orchestrator import Orchestrator

logger = logging.getLogger(__name__)


def _build_application(config: Config, orchestrator: Orchestrator) -> Application:
    """Construct and configure the telegram Application object."""
    app = Application.builder().token(config.telegram_token).build()

    # ---- command handlers ----

    async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:  # noqa: ARG001
        assert update.effective_user is not None
        assert update.message is not None
        await update.message.reply_text(
            f"👋 Hello, {update.effective_user.first_name}!\n\n"
            "I'm your AI orchestrator bot.  Send me any message and I'll route it "
            "to the best available agent.\n\n"
            "Commands:\n"
            "  /start  – show this message\n"
            "  /help   – show this message\n"
            "  /clear  – clear your conversation history\n"
            "  /agents – list available agents"
        )

    async def help_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:  # noqa: ARG001
        await start(update, ctx)

    async def clear_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:  # noqa: ARG001
        assert update.effective_user is not None
        assert update.message is not None
        orchestrator.clear_history(update.effective_user.id)
        await update.message.reply_text("🗑️ Your conversation history has been cleared.")

    async def agents_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:  # noqa: ARG001
        assert update.message is not None
        names = orchestrator._registry.available_agents  # noqa: SLF001
        if names:
            await update.message.reply_text("🤖 Available agents:\n" + "\n".join(f"  • {n}" for n in names))
        else:
            await update.message.reply_text("⚠️ No agents are currently registered.")

    # ---- message handler ----

    async def handle_message(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:  # noqa: ARG001
        assert update.message is not None
        assert update.effective_user is not None
        assert update.message.text is not None

        user = update.effective_user
        chat_id = update.message.chat_id
        text = update.message.text.strip()

        # Optional access control.
        if config.allowed_user_ids and user.id not in config.allowed_user_ids:
            logger.warning("Rejected message from unauthorized user %d", user.id)
            await update.message.reply_text("⛔ You are not authorized to use this bot.")
            return

        if not text:
            await update.message.reply_text("Please send a text message.")
            return

        if len(text) > config.max_message_length:
            await update.message.reply_text(
                f"⚠️ Your message is too long (limit: {config.max_message_length} chars)."
            )
            return

        # Show typing indicator while the agent is thinking.
        await update.message.chat.send_action(ChatAction.TYPING)

        reply = await orchestrator.handle_message(
            user_id=user.id,
            username=user.username or "",
            chat_id=chat_id,
            message_text=text,
        )

        await update.message.reply_text(reply)

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("clear", clear_cmd))
    app.add_handler(CommandHandler("agents", agents_cmd))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    return app


def run_bot(config: Config, orchestrator: Orchestrator) -> None:
    """Start the bot in long-polling mode (blocking)."""
    app = _build_application(config, orchestrator)
    logger.info("Starting bot in polling mode …")
    app.run_polling(drop_pending_updates=True)
