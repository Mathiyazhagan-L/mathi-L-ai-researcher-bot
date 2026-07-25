import sys
import multiprocessing
import uvicorn
from app.config.settings import settings
from app.telegram.bot import build_bot_app

def configure_encoding():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

def start_api():
    configure_encoding()
    print(f"🚀 [FastAPI] Starting ResearchX AI API on http://localhost:{settings.PORT} (bound to {settings.HOST})")
    uvicorn.run("app.api.app:app", host=settings.HOST, port=settings.PORT, log_level="info")

def start_bot():
    configure_encoding()
    print("🤖 [Telegram Bot] Starting ResearchX AI Bot polling...")
    try:
        bot_app = build_bot_app()
        bot_app.run_polling(bootstrap_retries=5, drop_pending_updates=True)
    except Exception as e:
        print(f"⚠️ [Telegram Bot] Failed to start polling: {e}")

if __name__ == "__main__":
    configure_encoding()
    print(f"=== Starting {settings.PROJECT_NAME} ===")
    print(f"Tagline: {settings.TAGLINE}\n")
    
    api_process = multiprocessing.Process(target=start_api)
    bot_process = multiprocessing.Process(target=start_bot)

    api_process.start()
    bot_process.start()

    api_process.join()
    bot_process.join()
