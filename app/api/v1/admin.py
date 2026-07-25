from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.database.models import User, ResearchSession, ResearchSource, Report

router = APIRouter(prefix="/admin", tags=["Admin Dashboard"])

@router.get("/stats")
def get_admin_stats(db: Session = Depends(get_db)):
    return {
        "total_users": db.query(User).count(),
        "total_research_sessions": db.query(ResearchSession).count(),
        "total_reports": db.query(Report).count(),
        "total_sources": db.query(ResearchSource).count(),
        "enabled_sources": db.query(ResearchSource).filter(ResearchSource.is_enabled == True).count()
    }
