import uuid
import json
from sqlalchemy.orm import Session
from app.agents.router_agent import classify_user_query
from app.agents.research_crew import generate_general_knowledge_report, run_multi_agent_research
from app.database.models import User, ResearchSession, Report
from app.schemas.report import ResearchResult
from app.services.memory_service import MemoryService

class ResearchService:

    @staticmethod
    def process_research_request(db: Session, user: User, query: str) -> ResearchResult:
        # 1. Routing classification
        decision = classify_user_query(query)
        
        session_id = str(uuid.uuid4())
        session = ResearchSession(
            session_id=session_id,
            user_id=user.id,
            query=query,
            intent=decision.intent,
            requires_search=decision.requires_search,
            routing_reason=decision.reason,
            status="researching"
        )
        db.add(session)
        db.commit()
        db.refresh(session)
        
        # 2. Execution depending on requires_search
        if not decision.requires_search:
            result = generate_general_knowledge_report(query)
        else:
            result = run_multi_agent_research(query, decision.intent, decision.sources)

        # 3. Store Report
        report_db = Report(
            session_id=session.id,
            title=result.title,
            content_markdown=result.content_markdown,
            sources_json=json.dumps(result.sources),
            citations_json=json.dumps([c.model_dump() for c in result.citations])
        )
        db.add(report_db)
        session.status = "completed"
        db.commit()
        
        # Store in Chat Memory
        MemoryService.add_chat_message(db, user.id, "user", query)
        MemoryService.add_chat_message(db, user.id, "assistant", f"Report Generated: {result.title}")

        return result
