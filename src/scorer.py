from src.models import NewsItem
from typing import List
from datetime import datetime, timezone

class Scorer:
    def __init__(self):
        self.hidden_kw = ['stealth', 'silent release', 'unannounced', 'quietly']
        self.major_kw = ['announce', 'launch', 'introducing', 'release', 'groundbreaking']
        self.low_value_kw = ['rumor', 'leak', 'opinion', 'review', 'deal', 'discount']
        self.trending_kw = ['trending', 'viral', 'surge', 'popular']

    def score_items(self, items: List[NewsItem], keep_top: int = 100) -> List[NewsItem]:
        now = datetime.now(timezone.utc)
        for item in items:
            text = f"{item.title} {item.description}".lower()
            
            if any(kw in text for kw in self.hidden_kw):
                item.score += 5
            if any(kw in text for kw in self.major_kw):
                item.score += 3
            
            if (now - item.date.replace(tzinfo=timezone.utc)).total_seconds() < 86400:
                item.score += 3
                
            if item.github_url or 'github' in text or 'open source' in text:
                item.score += 2
                
            if any(kw in text for kw in self.trending_kw) or item.source == "GitHub Trending":
                item.score += 2
                
            if any(kw in text for kw in self.low_value_kw):
                item.score -= 2
                
        items.sort(key=lambda x: x.score, reverse=True)
        return items[:keep_top]
