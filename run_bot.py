from app.telegram.bot import build_bot_app

if __name__ == "__main__":
    print("🤖 Starting ResearchX AI Telegram Bot...")
    bot_app = build_bot_app()
    bot_app.run_polling()
