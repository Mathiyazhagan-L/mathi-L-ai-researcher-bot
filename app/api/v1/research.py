import os
from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import FileResponse, HTMLResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from app.database.connection import get_db
from app.services.memory_service import MemoryService
from app.services.research_service import ResearchService
from app.schemas.report import ResearchResult
from app.exporters.pdf_exporter import generate_pdf_report
from app.exporters.docx_exporter import generate_docx_report
from app.exporters.markdown_exporter import generate_markdown_report
from app.exporters.html_exporter import generate_html_report

router = APIRouter(prefix="/research", tags=["Research System"])

class ResearchQueryRequest(BaseModel):
    user_id: str = "web_user"
    query: str

class ExportRequest(BaseModel):
    title: str
    content: str
    citations: Optional[List[Dict[str, Any]]] = []

@router.post("/query", response_model=ResearchResult)
def execute_research(payload: ResearchQueryRequest, db: Session = Depends(get_db)):
    user = MemoryService.get_or_create_user(db, telegram_id=payload.user_id)
    return ResearchService.process_research_request(db, user, payload.query)

@router.post("/export/pdf")
def export_pdf(payload: ExportRequest):
    os.makedirs("temp_exports", exist_ok=True)
    filepath = f"temp_exports/report_{os.urandom(4).hex()}.pdf"
    generate_pdf_report(payload.title, payload.content, filepath, payload.citations)
    return FileResponse(filepath, media_type="application/pdf", filename=f"{payload.title}.pdf")

@router.post("/export/docx")
def export_docx(payload: ExportRequest):
    os.makedirs("temp_exports", exist_ok=True)
    filepath = f"temp_exports/report_{os.urandom(4).hex()}.docx"
    generate_docx_report(payload.title, payload.content, filepath, payload.citations)
    return FileResponse(filepath, media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document", filename=f"{payload.title}.docx")

@router.post("/export/html")
def export_html(payload: ExportRequest):
    html_content = generate_html_report(payload.title, payload.content, payload.citations)
    return Response(content=html_content, media_type="text/html")
