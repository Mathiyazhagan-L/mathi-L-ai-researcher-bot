import arxiv
from typing import List, Dict, Any

def search_arxiv(query: str, max_results: int = 3) -> List[Dict[str, Any]]:
    results = []
    try:
        client = arxiv.Client()
        search = arxiv.Search(
            query=query,
            max_results=max_results,
            sort_by=arxiv.SortCriterion.Relevance
        )
        for result in client.results(search):
            authors = ", ".join([a.name for a in result.authors[:3]])
            results.append({
                "title": f"Arxiv: {result.title}",
                "url": result.entry_id,
                "snippet": f"Authors: {authors}. Abstract: {result.summary[:400]}...",
                "author": authors,
                "year": str(result.published.year) if result.published else None
            })
    except Exception as e:
        print(f"Arxiv search error: {e}")
    return results
