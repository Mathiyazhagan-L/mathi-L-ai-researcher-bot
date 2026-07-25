import requests
from bs4 import BeautifulSoup
from typing import Optional

def scrape_url(url: str, timeout: int = 4) -> Optional[str]:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "DNT": "1"
    }
    try:
        session = requests.Session()
        response = session.get(url, headers=headers, timeout=timeout, allow_redirects=True)
        if response.status_code == 200 and "text/html" in response.headers.get("Content-Type", ""):
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove useless tags
            for element in soup(["script", "style", "nav", "footer", "header", "aside", "form", "svg", "iframe"]):
                element.decompose()
                
            main_content = soup.find('article') or soup.find('main') or soup.find('div', id='content') or soup.body
            if not main_content:
                return None

            paragraphs = main_content.find_all(['p', 'h1', 'h2', 'h3', 'li'])
            text_blocks = []
            for p in paragraphs:
                txt = p.get_text().strip()
                if len(txt) > 25:
                    text_blocks.append(txt)

            full_text = "\n".join(text_blocks)
            return full_text[:2500] if full_text else None
    except Exception as e:
        print(f"Scrape URL fast-pass notice for {url}: {e}")
    return None
