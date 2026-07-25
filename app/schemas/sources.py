from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class SourceBase(BaseModel):
    name: str
    domain: Optional[str] = None
    category: str = "documentation"
    priority: int = 1
    is_enabled: bool = True
    search_method: str = "google"
    api_url: Optional[str] = None
    description: Optional[str] = None

class SourceCreate(SourceBase):
    pass

class SourceUpdate(BaseModel):
    name: Optional[str] = None
    domain: Optional[str] = None
    category: Optional[str] = None
    priority: Optional[int] = None
    is_enabled: Optional[bool] = None
    search_method: Optional[str] = None
    api_url: Optional[str] = None
    description: Optional[str] = None

class SourceResponse(SourceBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
