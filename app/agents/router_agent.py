import json
import time
from langchain_core.messages import SystemMessage, HumanMessage
from app.llm.factory import get_llm
from app.prompts.router_prompt import ROUTER_SYSTEM_PROMPT
from app.schemas.routing import RoutingDecision

def classify_user_query(query: str, provider: str = None) -> RoutingDecision:
    messages = [
        SystemMessage(content=ROUTER_SYSTEM_PROMPT),
        HumanMessage(content=f"User Query: {query}")
    ]
    
    content = ""
    for attempt in range(3):
        try:
            llm = get_llm(provider=provider, temperature=0.0)
            response = llm.invoke(messages)
            content = response.content.strip()
            break
        except Exception as err:
            print(f"Attempt {attempt + 1} router LLM invocation failed: {err}")
            if attempt < 2:
                time.sleep(2 * (attempt + 1))
            else:
                return RoutingDecision(
                    requires_search=True,
                    intent="multi_source",
                    sources=["google"],
                    reason="Rate limit fallback classification."
                )

    if content.startswith("```"):
        lines = content.splitlines()
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]
        content = "\n".join(lines).strip()
        
    try:
        data = json.loads(content)
        return RoutingDecision(**data)
    except Exception as e:
        print(f"Error parsing router JSON: {e}, fallback used.")
        return RoutingDecision(
            requires_search=True,
            intent="multi_source",
            sources=["google"],
            reason="Fallback default classification."
        )
