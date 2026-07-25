from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database.connection import get_db
from app.schemas.sources import SourceResponse, SourceCreate, SourceUpdate
from app.services.source_registry import SourceRegistryService

router = APIRouter(prefix="/sources", tags=["Source Registry"])

@router.get("/", response_model=List[SourceResponse])
def get_sources(enabled_only: bool = False, category: Optional[str] = None, db: Session = Depends(get_db)):
    return SourceRegistryService.list_sources(db, enabled_only=enabled_only, category=category)

@router.post("/", response_model=SourceResponse)
def create_source(source: SourceCreate, db: Session = Depends(get_db)):
    return SourceRegistryService.create_source(db, source)

@router.put("/{source_id}", response_model=SourceResponse)
def update_source(source_id: int, source: SourceUpdate, db: Session = Depends(get_db)):
    updated = SourceRegistryService.update_source(db, source_id, source)
    if not updated:
        raise HTTPException(status_code=404, detail="Source not found")
    return updated

@router.delete("/{source_id}")
def delete_source(source_id: int, db: Session = Depends(get_db)):
    success = SourceRegistryService.delete_source(db, source_id)
    if not success:
        raise HTTPException(status_code=404, detail="Source not found")
    return {"message": "Source deleted successfully"}
