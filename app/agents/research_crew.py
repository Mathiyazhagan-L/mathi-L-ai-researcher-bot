import time
import json
from typing import List, Dict, Any
from concurrent.futures import ThreadPoolExecutor, as_completed
from langchain_core.messages import SystemMessage, HumanMessage
from app.llm.factory import get_llm
from app.tools.duckduckgo import search_duckduckgo
from app.tools.wikipedia import search_wikipedia
from app.tools.arxiv import search_arxiv
from app.tools.scraper import scrape_url
from app.schemas.report import ResearchResult, Citation

GENERAL_KNOWLEDGE_SYSTEM_PROMPT = """You are an expert AI Assistant.
Analyze the user's question and adapt your answer length:
1. If the user asks a short, simple, or direct factual question (e.g. "when did AI start?", "who invented Python?", "what is 2+2?"), provide a clear, concise, direct answer in 2-4 sentences without unnecessary headers or long essays.
2. If the query asks for a detailed breakdown, tutorial, or comprehensive guide, provide a structured markdown response with clear headings:
## Definition
## Working
## Examples
## Applications
## Advantages
## Disadvantages
## Conclusion
"""

REPORT_SYNTHESIS_SYSTEM_PROMPT = """You are the Senior Writer & Synthesizer Agent for ResearchX AI.
Your primary task is to synthesize the LIVE gathered web research data into a clear, factual, up-to-date response.

CRITICAL INSTRUCTIONS:
1. Base your answers strictly on the LIVE scraped web facts and snippets provided in the Gathered Research Data.
2. Do NOT rely solely on static pre-training knowledge if new live facts exist in the gathered research.
3. Cite your sources clearly using Markdown hyperlinked titles (e.g., [Title](URL)).
4. If the user query is a simple factual request, provide a concise 2-3 paragraph report with citations. If it is complex research, provide a full structured breakdown.
"""

def safe_llm_invoke(messages, provider=None, temperature=0.2, retries=3):
    for attempt in range(retries):
        try:
            llm = get_llm(provider=provider, temperature=temperature)
            res = llm.invoke(messages)
            return res.content.strip()
        except Exception as e:
            print(f"LLM invoke attempt {attempt+1} failed: {e}")
            if attempt < retries - 1:
                time.sleep(2 * (attempt + 1))
            else:
                return "The system is currently experiencing high demand. Please try your request again in a few moments."

def generate_general_knowledge_report(query: str, provider: str = None) -> ResearchResult:
    messages = [
        SystemMessage(content=GENERAL_KNOWLEDGE_SYSTEM_PROMPT),
        HumanMessage(content=query)
    ]
    content = safe_llm_invoke(messages, provider=provider, temperature=0.2)
    
    first_line = content.splitlines()[0] if content else f"Answer: {query}"
    title = first_line.replace("#", "").strip() if first_line.startswith("#") else f"Answer: {query}"

    return ResearchResult(
        query=query,
        intent="general_knowledge",
        requires_search=False,
        title=title,
        content_markdown=content,
        sources=["LLM Knowledge Base"],
        citations=[]
    )

def run_multi_agent_research(query: str, intent: str, target_sources: List[str] = None, provider: str = None) -> ResearchResult:
    gathered_raw_results: List[Dict[str, Any]] = []
    citations: List[Citation] = []

    # 1. Execute Multi-Source Search in Parallel
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = []
        if intent in ["academic", "arxiv"]:
            futures.append(executor.submit(search_arxiv, query, 4))
        else:
            futures.append(executor.submit(search_duckduckgo, query, 6))
            futures.append(executor.submit(search_wikipedia, query, 2))
            if intent == "academic":
                futures.append(executor.submit(search_arxiv, query, 3))
        
        for future in as_completed(futures):
            try:
                res = future.result()
                if res:
                    gathered_raw_results.extend(res)
            except Exception as e:
                print(f"Search task error: {e}")

    # Deduplicate by URL
    seen_urls = set()
    unique_results = []
    for item in gathered_raw_results:
        url = item.get("url")
        if url and url not in seen_urls:
            seen_urls.add(url)
            unique_results.append(item)

    # 2. Parallel Deep Scraping for Top Results
    top_urls = [item["url"] for item in unique_results[:3] if item.get("url")]
    scraped_data = {}
    
    with ThreadPoolExecutor(max_workers=3) as executor:
        future_to_url = {executor.submit(scrape_url, url): url for url in top_urls}
        for future in as_completed(future_to_url):
            url = future_to_url[future]
            try:
                scraped_data[url] = future.result()
            except Exception as e:
                scraped_data[url] = ""

    # Build Citations and Context
    context_blocks = []
    for idx, item in enumerate(unique_results[:6], 1):
        title = item.get("title", f"Source {idx}")
        url = item.get("url", "#")
        snippet = item.get("snippet", "")
        body = (scraped_data.get(url) or "")[:1000]
        
        cit = Citation(title=f"[{idx}] {title}", url=url, snippet=snippet[:200])
        citations.append(cit)
        
        context_blocks.append(
            f"--- Source [{idx}]: {title} ({url}) ---\n"
            f"Snippet: {snippet}\n"
            f"Extracted Content: {body}\n"
        )

    full_context = "\n".join(context_blocks)
    
    # 3. LLM Synthesis
    synthesis_prompt = f"""User Research Query: {query}
Intent Category: {intent}

Gathered Live Web Research Data:
{full_context}

Synthesize a comprehensive, well-structured markdown research report based on the gathered data above.
"""
    messages = [
        SystemMessage(content=REPORT_SYNTHESIS_SYSTEM_PROMPT),
        HumanMessage(content=synthesis_prompt)
    ]
    
    report_content = safe_llm_invoke(messages, provider=provider, temperature=0.2)
    sources_list = [item.get("url") for item in unique_results if item.get("url")]

    return ResearchResult(
        query=query,
        intent=intent,
        requires_search=True,
        title=f"Comprehensive Research Report: {query.title()}",
        content_markdown=report_content,
        sources=sources_list,
        citations=citations
    )
