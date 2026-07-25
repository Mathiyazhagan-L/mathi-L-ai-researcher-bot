import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any

def search_duckduckgo(query: str, max_results: int = 6, site: str = None) -> List[Dict[str, Any]]:
    search_query = f"site:{site} {query}" if site else query
    results = []

    # Method 1: Try DDGS python package
    try:
        from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            for r in ddgs.text(search_query, max_results=max_results):
                title = r.get("title", "")
                url = r.get("href", r.get("link", ""))
                snippet = r.get("body", r.get("snippet", ""))
                if url and title:
                    results.append({"title": title, "url": url, "snippet": snippet})
        if results:
            return results
    except Exception as e:
        print(f"DDGS package search notice: {e}, using HTTP fallback...")

    # Method 2: HTML Direct Search Fallback
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        }
        resp = requests.post("https://html.duckduckgo.com/html/", data={"q": search_query}, headers=headers, timeout=8)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, "html.parser")
            for a in soup.find_all("a", class_="result__a", limit=max_results):
                title = a.get_text().strip()
                url = a.get("href", "")
                if url.startswith("//duckduckgo.com/l/?uddg="):
                    import urllib.parse
                    parsed = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
                    url = parsed.get("uddg", [url])[0]
                parent = a.find_parent("div", class_="result__body")
                snippet = ""
                if parent:
                    snippet_el = parent.find("a", class_="result__snippet")
                    if snippet_el:
                        snippet = snippet_el.get_text().strip()
                if title and url:
                    results.append({"title": title, "url": url, "snippet": snippet})
    except Exception as e:
        print(f"DuckDuckGo HTML fallback error: {e}")

    return results
