import unittest
import os
from sqlalchemy.orm import Session
from app.database.connection import init_db, SessionLocal
from app.services.source_registry import seed_default_sources, SourceRegistryService
from app.services.memory_service import MemoryService
from app.agents.router_agent import classify_user_query
from app.services.research_service import ResearchService
from app.exporters.pdf_exporter import generate_pdf_report
from app.exporters.docx_exporter import generate_docx_report
from app.exporters.markdown_exporter import generate_markdown_report
from app.exporters.html_exporter import generate_html_report

class TestResearchXPipeline(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        init_db()
        db = SessionLocal()
        seed_default_sources(db)
        db.close()

    def test_01_source_registry(self):
        db: Session = SessionLocal()
        sources = SourceRegistryService.list_sources(db)
        db.close()
        self.assertGreater(len(sources), 0, "Default sources should be seeded")

    def test_02_router_classification(self):
        decision = classify_user_query("What is Machine Learning?")
        self.assertIsNotNone(decision.intent)
        self.assertIsInstance(decision.requires_search, bool)

    def test_03_research_execution(self):
        db: Session = SessionLocal()
        user = MemoryService.get_or_create_user(db, telegram_id="12345678")
        result = ResearchService.process_research_request(db, user, "Explain CrewAI Memory")
        db.close()
        self.assertIsNotNone(result.title)
        self.assertGreater(len(result.content_markdown), 50)

    def test_04_exporters(self):
        os.makedirs("temp_test", exist_ok=True)
        title = "Test AI Report"
        content = "## Introduction\nThis is a test research report content."
        cites = [{"title": "Test Source", "url": "https://example.com", "snippet": "Sample snippet"}]

        md_path = "temp_test/test.md"
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(generate_markdown_report(title, content, cites))
        self.assertTrue(os.path.exists(md_path))

        html_path = "temp_test/test.html"
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(generate_html_report(title, content, cites))
        self.assertTrue(os.path.exists(html_path))

        pdf_path = generate_pdf_report(title, content, "temp_test/test.pdf", cites)
        self.assertTrue(os.path.exists(pdf_path))

        docx_path = generate_docx_report(title, content, "temp_test/test.docx", cites)
        self.assertTrue(os.path.exists(docx_path))

if __name__ == "__main__":
    unittest.main()
