from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class Citation(BaseModel):
    title: str
    url: str
    snippet: Optional[str] = None
    author: Optional[str] = None
    year: Optional[str] = None

class ResearchResult(BaseModel):
    query: str
    intent: str
    requires_search: bool
    title: str
    content_markdown: str
    sources: List[str] = []
    citations: List[Citation] = []
