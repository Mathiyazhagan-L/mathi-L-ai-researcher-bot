from pydantic import BaseModel, HttpUrl
from typing import Optional
from datetime import datetime

class NewsItem(BaseModel):
    title: str
    source: str
    url: str
    description: str
    date: datetime
    github_url: Optional[str] = None
    reddit_url: Optional[str] = None
    video_url: Optional[str] = None
    score: int = 0
    category: Optional[str] = None
    summary_what: Optional[str] = None
    summary_why: Optional[str] = None
    summary_how: Optional[str] = None
