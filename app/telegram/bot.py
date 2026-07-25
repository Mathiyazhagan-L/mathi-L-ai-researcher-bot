import logging
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, filters
from telegram.request import HTTPXRequest

from app.config.settings import settings
from app.database.connection import init_db, SessionLocal
from app.services.source_registry import seed_default_sources
from app.telegram.handlers import start_command, help_command, research_handler, callback_handler

logger = logging.getLogger(__name__)

async def error_handler(update, context):
    logger.warning(f"Telegram Bot network update warning: {context.error}")

def build_bot_app():
    if not settings.TELEGRAM_BOT_TOKEN:
        raise ValueError("TELEGRAM_BOT_TOKEN is not set in environment.")

    init_db()
    db = SessionLocal()
    try:
        seed_default_sources(db)
    finally:
        db.close()

    request_config = HTTPXRequest(
        connect_timeout=30.0,
        read_timeout=30.0,
        write_timeout=30.0,
        pool_timeout=30.0
    )

    app = ApplicationBuilder().token(settings.TELEGRAM_BOT_TOKEN).request(request_config).build()

    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("research", research_handler))
    app.add_handler(CallbackQueryHandler(callback_handler))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), research_handler))
    app.add_error_handler(error_handler)

    return app

if __name__ == "__main__":
    print("Starting ResearchX AI Telegram Bot...")
    bot_app = build_bot_app()
    bot_app.run_polling()
