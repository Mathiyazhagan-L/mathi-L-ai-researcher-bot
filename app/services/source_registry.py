from sqlalchemy.orm import Session
from app.database.models import ResearchSource
from app.schemas.sources import SourceCreate, SourceUpdate
from typing import List, Optional

DEFAULT_SOURCES = [
    {"name": "OpenAI Docs", "domain": "platform.openai.com", "category": "documentation", "priority": 1, "search_method": "google", "description": "Official OpenAI API documentation"},
    {"name": "LangChain Docs", "domain": "python.langchain.com", "category": "documentation", "priority": 1, "search_method": "google", "description": "Official LangChain documentation"},
    {"name": "CrewAI Docs", "domain": "docs.crewai.com", "category": "documentation", "priority": 1, "search_method": "google", "description": "Official CrewAI documentation"},
    {"name": "FastAPI Docs", "domain": "fastapi.tiangolo.com", "category": "documentation", "priority": 1, "search_method": "google", "description": "Official FastAPI documentation"},
    {"name": "Python Docs", "domain": "docs.python.org", "category": "documentation", "priority": 1, "search_method": "google", "description": "Official Python 3 documentation"},
    {"name": "Microsoft Learn", "domain": "learn.microsoft.com", "category": "documentation", "priority": 2, "search_method": "google", "description": "Microsoft technical documentation"},
    {"name": "AWS Docs", "domain": "docs.aws.amazon.com", "category": "documentation", "priority": 2, "search_method": "google", "description": "Amazon Web Services documentation"},
    {"name": "Wikipedia", "domain": "wikipedia.org", "category": "encyclopedia", "priority": 1, "search_method": "api", "description": "Wikipedia online encyclopedia"},
    {"name": "Arxiv", "domain": "arxiv.org", "category": "academic", "priority": 1, "search_method": "api", "description": "Arxiv e-print repository"},
    {"name": "GitHub", "domain": "github.com", "category": "code", "priority": 2, "search_method": "google", "description": "GitHub software repositories"},
]

def seed_default_sources(db: Session):
    existing_count = db.query(ResearchSource).count()
    if existing_count == 0:
        for s in DEFAULT_SOURCES:
            src = ResearchSource(**s)
            db.add(src)
        db.commit()

class SourceRegistryService:

    @staticmethod
    def list_sources(db: Session, enabled_only: bool = False, category: Optional[str] = None) -> List[ResearchSource]:
        query = db.query(ResearchSource)
        if enabled_only:
            query = query.filter(ResearchSource.is_enabled == True)
        if category:
            query = query.filter(ResearchSource.category == category)
        return query.order_by(ResearchSource.priority.asc(), ResearchSource.name.asc()).all()

    @staticmethod
    def create_source(db: Session, data: SourceCreate) -> ResearchSource:
        src = ResearchSource(**data.model_dump())
        db.add(src)
        db.commit()
        db.refresh(src)
        return src

    @staticmethod
    def update_source(db: Session, source_id: int, data: SourceUpdate) -> Optional[ResearchSource]:
        src = db.query(ResearchSource).filter(ResearchSource.id == source_id).first()
        if not src:
            return None
        for key, val in data.model_dump(exclude_unset=True).items():
            setattr(src, key, val)
        db.commit()
        db.refresh(src)
        return src

    @staticmethod
    def delete_source(db: Session, source_id: int) -> bool:
        src = db.query(ResearchSource).filter(ResearchSource.id == source_id).first()
        if not src:
            return False
        db.delete(src)
        db.commit()
        return True
