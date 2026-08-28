"""
bot.py

Telegram front-end for the AI Reporting Assistant.

Design goal: the bot itself stays thin. All the "intelligence" lives in
report_generator.py, so this file only has to worry about wiring chat
commands to that function and handling Telegram-specific concerns
(auth, formatting, error messages).

Commands:
    /start   - greet the user and explain what the bot does
    /report  - generate and send the latest business report
    /help    - list available commands
"""

import logging
import os

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from report_generator import generate_report

load_dotenv()

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# Only these Telegram user IDs may trigger reports. Keeps the bot from
# being usable by anyone who happens to find it. Set via .env.
ALLOWED_USER_IDS = {
    int(uid) for uid in os.getenv("ALLOWED_USER_IDS", "").split(",") if uid.strip()
}


def _is_authorized(user_id: int) -> bool:
    # If no allow-list is configured, default to "everyone" for local testing.
    return not ALLOWED_USER_IDS or user_id in ALLOWED_USER_IDS


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Hi! I'm your AI Reporting Assistant.\n\n"
        "Send /report and I'll pull the latest business data and send you "
        "a short, plain-language summary. Send /help for more."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Commands:\n"
        "/report - generate the latest business report\n"
        "/help - show this message"
    )


async def report(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id

    if not _is_authorized(user_id):
        await update.message.reply_text("Sorry, you're not authorized to run this.")
        logger.warning("Unauthorized /report attempt from user_id=%s", user_id)
        return

    await update.message.reply_text("Generating your report, one moment...")

    try:
        summary = generate_report()
        await update.message.reply_text(summary)
    except FileNotFoundError as e:
        await update.message.reply_text(f"Couldn't find the data file: {e}")
    except Exception:
        logger.exception("Failed to generate report")
        await update.message.reply_text(
            "Something went wrong generating the report. Check the logs."
        )


def main() -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError(
            "TELEGRAM_BOT_TOKEN is not set. Copy .env.example to .env and fill it in."
        )

    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("report", report))

    logger.info("Bot starting (polling mode)...")
    app.run_polling()


if __name__ == "__main__":
    main()
