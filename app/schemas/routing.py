from pydantic import BaseModel, Field
from typing import List, Optional

class RoutingDecision(BaseModel):
    requires_search: bool = Field(description="Whether external web/academic research is required")
    intent: str = Field(description="One of: general_knowledge, documentation, latest_news, academic, website_specific, multi_source, comparison, hybrid")
    sources: List[str] = Field(default=[], description="List of source registry keys or target platforms")
    reason: str = Field(description="Explanation for the routing decision")
