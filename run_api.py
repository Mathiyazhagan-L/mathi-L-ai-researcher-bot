import uvicorn
from app.config.settings import settings

if __name__ == "__main__":
    print(f"Starting ResearchX AI FastAPI Server on http://localhost:{settings.PORT}...")
    uvicorn.run("app.api.app:app", host=settings.HOST, port=settings.PORT, reload=True)
