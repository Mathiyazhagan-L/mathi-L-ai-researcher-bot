import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor

def generate_docx_report(title: str, content: str, filepath: str, citations: list = None):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    doc = Document()
    
    # Title
    heading = doc.add_heading(title, level=0)
    for run in heading.runs:
        run.font.color.rgb = RGBColor(0x1A, 0x36, 0x5D)
        
    lines = content.split("\n")
    for line in lines:
        line_str = line.strip()
        if not line_str or line_str.startswith("# "):
            continue
        if line_str.startswith("## "):
            h = doc.add_heading(line_str.replace("## ", ""), level=1)
            for run in h.runs:
                run.font.color.rgb = RGBColor(0x2B, 0x6C, 0xB0)
        elif line_str.startswith("### "):
            h = doc.add_heading(line_str.replace("### ", ""), level=2)
            for run in h.runs:
                run.font.color.rgb = RGBColor(0x31, 0x82, 0xCE)
        else:
            doc.add_paragraph(line_str)
            
    if citations:
        doc.add_heading("References & Citations", level=1)
        for cite in citations:
            t = cite.get("title", "Link")
            u = cite.get("url", "#")
            p = doc.add_paragraph(style='List Bullet')
            p.add_run(f"{t}: ").bold = True
            p.add_run(u).italic = True
            
    doc.save(filepath)
    return filepath
