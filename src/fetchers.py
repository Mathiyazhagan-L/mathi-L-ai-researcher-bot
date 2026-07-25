import feedparser
import requests
from datetime import datetime, timezone
from dateutil.parser import parse
from src.models import NewsItem
from typing import List
import concurrent.futures

RSS_FEEDS = {
    "TechCrunch": "https://techcrunch.com/feed/",
    "Ars Technica": "http://feeds.arstechnica.com/arstechnica/index",
    "The Verge": "https://www.theverge.com/rss/index.xml",
    "MIT Tech Review": "https://www.technologyreview.com/feed/",
    "Wired": "https://www.wired.com/feed/rss",
    "TechRadar": "https://www.techradar.com/rss",
    "Engadget": "https://www.engadget.com/rss.xml",
    "Mashable": "https://mashable.com/feeds/rss/all",
    "VentureBeat": "http://feeds.feedburner.com/venturebeat/S_Xf",
    "9to5Mac": "https://9to5mac.com/feed/",
    "Android Central": "https://www.androidcentral.com/rss.xml",
    "ZDNet": "https://www.zdnet.com/news/rss.xml",
    "CNET": "https://www.cnet.com/rss/news/",
    "Hacker News": "https://news.ycombinator.com/rss",
    "BBC Technology": "http://feeds.bbci.co.uk/news/technology/rss.xml"
}

class DataFetcher:
    def __init__(self):
        self.now = datetime.now(timezone.utc)
    
    def fetch_rss(self, source: str, url: str) -> List[NewsItem]:
        items = []
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries:
                pub_date = parse(entry.published) if hasattr(entry, 'published') else self.now
                # keep last 24h
                if (self.now - pub_date.replace(tzinfo=timezone.utc)).total_seconds() < 86400:
                    items.append(NewsItem(
                        title=entry.title,
                        source=source,
                        url=entry.link,
                        description=entry.get("summary", ""),
                        date=pub_date
                    ))
        except Exception as e:
            print(f"Error fetching RSS {source}: {e}")
        return items

    def fetch_github_trending(self) -> List[NewsItem]:
        items = []
        try:
            query_date = (self.now.replace(hour=0, minute=0, second=0)).strftime("%Y-%m-%d")
            url = f"https://api.github.com/search/repositories?q=created:>{query_date}&sort=stars&order=desc"
            response = requests.get(url, timeout=10).json()
            for repo in response.get("items", [])[:30]:
                created_at = parse(repo["created_at"])
                items.append(NewsItem(
                    title=f"New Trending Repo: {repo['full_name']}",
                    source="GitHub Trending",
                    url=repo["html_url"],
                    description=repo.get("description", "") or "",
                    date=created_at,
                    github_url=repo["html_url"]
                ))
        except Exception as e:
            print(f"Error fetching GitHub: {e}")
        return items

    def fetch_all(self) -> List[NewsItem]:
        results = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(self.fetch_rss, source, url) for source, url in RSS_FEEDS.items()]
            futures.append(executor.submit(self.fetch_github_trending))
            
            for future in concurrent.futures.as_completed(futures):
                results.extend(future.result())
        return results
