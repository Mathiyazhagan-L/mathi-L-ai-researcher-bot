import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def generate_pdf_report(title: str, content: str, filepath: str, citations: list = None):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    doc = SimpleDocTemplate(
        filepath,
        pagesize=letter,
        rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40
    )
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=22,
        leading=26,
        textColor=colors.HexColor('#1A365D'),
        spaceAfter=15
    )
    heading2_style = ParagraphStyle(
        'DocHeading2',
        parent=styles['Heading2'],
        fontSize=14,
        leading=18,
        textColor=colors.HexColor('#2B6CB0'),
        spaceBefore=12,
        spaceAfter=6
    )
    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['BodyText'],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#2D3748'),
        spaceAfter=8
    )
    
    elements = []
    
    # Title
    elements.append(Paragraph(title, title_style))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#3182CE'), spaceAfter=15))
    
    # Content lines
    lines = content.split("\n")
    for line in lines:
        line_str = line.strip()
        if not line_str:
            elements.append(Spacer(1, 6))
            continue
        if line_str.startswith("# "):
            continue
        elif line_str.startswith("## "):
            elements.append(Paragraph(line_str.replace("## ", ""), heading2_style))
        elif line_str.startswith("### "):
            elements.append(Paragraph(line_str.replace("### ", ""), heading2_style))
        else:
            clean_text = line_str.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            elements.append(Paragraph(clean_text, body_style))
            
    if citations:
        elements.append(Spacer(1, 15))
        elements.append(Paragraph("References & Citations", heading2_style))
        elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#CBD5E0'), spaceAfter=10))
        for cite in citations:
            t = cite.get("title", "Link").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            u = cite.get("url", "#").replace("&", "&amp;")
            elements.append(Paragraph(f"<b>• {t}</b> - <i>{u}</i>", body_style))
            
    doc.build(elements)
    return filepath
