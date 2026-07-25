import requests
from typing import List, Dict, Any

def search_wikipedia(query: str, max_results: int = 3) -> List[Dict[str, Any]]:
    results = []
    try:
        url = "https://en.wikipedia.org/w/api.php"
        params = {
            "action": "query",
            "list": "search",
            "srsearch": query,
            "format": "json",
            "srlimit": max_results
        }
        headers = {"User-Agent": "ResearchX-AI-Bot/1.0 (contact@researchx.ai)"}
        res = requests.get(url, params=params, headers=headers, timeout=10).json()
        search_hits = res.get("query", {}).get("search", [])
        for hit in search_hits:
            page_id = hit.get("pageid")
            title = hit.get("title")
            snippet = hit.get("snippet", "").replace('<span class="searchmatch">', '').replace('</span>', '')
            page_url = f"https://en.wikipedia.org/?curid={page_id}"
            results.append({
                "title": f"Wikipedia: {title}",
                "url": page_url,
                "snippet": snippet
            })
    except Exception as e:
        print(f"Wikipedia search error: {e}")
    return results
