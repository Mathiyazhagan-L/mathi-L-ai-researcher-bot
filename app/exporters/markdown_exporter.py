def generate_markdown_report(title: str, content: str, citations: list = None) -> str:
    md = f"# {title}\n\n"
    md += f"{content}\n\n"
    if citations:
        md += "## References & Citations\n\n"
        for idx, cite in enumerate(citations, 1):
            t = cite.get("title", "Link")
            u = cite.get("url", "#")
            s = cite.get("snippet", "")
            md += f"{idx}. [{t}]({u})\n"
            if s:
                md += f"   > {s}\n"
    return md
