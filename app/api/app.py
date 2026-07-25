import os
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from app.config.settings import settings
from app.database.connection import init_db, SessionLocal
from app.services.source_registry import seed_default_sources
from app.api.router import api_router

HTML_SEARCH_INTERFACE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ResearchX AI - Chrome AI Search</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
    <style>
        :root {
            --bg-primary: #0f172a;
            --bg-card: #1e293b;
            --bg-card-hover: #334155;
            --accent-glow: #6366f1;
            --accent-gradient: linear-gradient(135deg, #6366f1 0%, #a855f7 50%, #ec4899 100%);
            --text-main: #f8fafc;
            --text-muted: #94a3b8;
            --border-color: rgba(255, 255, 255, 0.1);
        }
        * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Outfit', 'Inter', sans-serif; }
        body { background-color: var(--bg-primary); color: var(--text-main); min-height: 100vh; display: flex; flex-direction: column; align-items: center; padding: 20px; }
        
        .container { width: 100%; max-width: 900px; display: flex; flex-direction: column; gap: 24px; margin-top: 20px; }
        
        header { text-align: center; margin-bottom: 10px; }
        .logo-badge { display: inline-flex; align-items: center; gap: 8px; background: rgba(99, 102, 241, 0.15); border: 1px solid rgba(99, 102, 241, 0.3); padding: 6px 14px; borderRadius: 20px; color: #818cf8; font-size: 0.85rem; font-weight: 600; letter-spacing: 0.5px; text-transform: uppercase; margin-bottom: 12px; }
        header h1 { font-size: 2.8rem; font-weight: 700; background: var(--accent-gradient); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 8px; }
        header p { color: var(--text-muted); font-size: 1.05rem; }

        /* Search Box */
        .search-wrapper { position: relative; background: var(--bg-card); border: 1px solid var(--border-color); border-radius: 16px; padding: 8px; box-shadow: 0 10px 30px rgba(0,0,0,0.4); backdrop-filter: blur(12px); transition: all 0.3s ease; }
        .search-wrapper:focus-within { border-color: var(--accent-glow); box-shadow: 0 0 25px rgba(99, 102, 241, 0.3); }
        .search-box { display: flex; align-items: center; gap: 12px; padding: 8px 12px; }
        .search-input { flex: 1; background: transparent; border: none; outline: none; color: var(--text-main); font-size: 1.1rem; padding: 8px; }
        .search-btn { background: var(--accent-gradient); border: none; color: white; padding: 12px 24px; border-radius: 12px; font-weight: 600; cursor: pointer; transition: transform 0.2s ease, opacity 0.2s ease; display: flex; align-items: center; gap: 8px; font-size: 1rem; }
        .search-btn:hover { opacity: 0.9; transform: translateY(-1px); }

        /* Suggestions chips */
        .chips-row { display: flex; gap: 10px; flex-wrap: wrap; margin-top: 10px; justify-content: center; }
        .chip { background: var(--bg-card); border: 1px solid var(--border-color); color: var(--text-muted); padding: 8px 14px; border-radius: 20px; font-size: 0.88rem; cursor: pointer; transition: all 0.2s ease; }
        .chip:hover { background: var(--bg-card-hover); color: var(--text-main); border-color: rgba(255,255,255,0.2); }

        /* Status & Results */
        .status-box { display: none; background: rgba(99, 102, 241, 0.1); border: 1px solid rgba(99, 102, 241, 0.3); border-radius: 12px; padding: 16px; text-align: center; color: #a5b4fc; font-weight: 500; }
        .spinner { display: inline-block; width: 18px; height: 18px; border: 3px solid rgba(255,255,255,.3); border-radius: 50%; border-top-color: #818cf8; animation: spin 1s ease-in-out infinite; margin-right: 8px; vertical-align: middle; }
        @keyframes spin { to { transform: rotate(360deg); } }

        .result-card { display: none; background: var(--bg-card); border: 1px solid var(--border-color); border-radius: 16px; padding: 28px; box-shadow: 0 15px 35px rgba(0,0,0,0.3); }
        .result-header { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid var(--border-color); padding-bottom: 16px; margin-bottom: 20px; }
        .result-title { font-size: 1.6rem; font-weight: 700; color: #f1f5f9; }
        .export-actions { display: flex; gap: 8px; }
        .action-btn { background: rgba(255, 255, 255, 0.08); border: 1px solid var(--border-color); color: var(--text-main); padding: 8px 14px; border-radius: 8px; font-size: 0.85rem; font-weight: 500; cursor: pointer; transition: all 0.2s ease; display: flex; align-items: center; gap: 6px; }
        .action-btn:hover { background: rgba(255, 255, 255, 0.18); transform: translateY(-1px); }

        .markdown-body { font-family: 'Inter', sans-serif; line-height: 1.7; color: #cbd5e1; font-size: 1.02rem; }
        .markdown-body h1, .markdown-body h2, .markdown-body h3 { color: #f8fafc; margin-top: 24px; margin-bottom: 12px; }
        .markdown-body h2 { font-size: 1.35rem; border-bottom: 1px solid var(--border-color); padding-bottom: 6px; }
        .markdown-body p { margin-bottom: 14px; }
        .markdown-body ul, .markdown-body ol { padding-left: 20px; margin-bottom: 14px; }
        .markdown-body li { margin-bottom: 6px; }

        .citations-section { margin-top: 30px; padding-top: 20px; border-top: 1px solid var(--border-color); }
        .citations-title { font-weight: 600; color: #94a3b8; font-size: 0.95rem; margin-bottom: 12px; text-transform: uppercase; letter-spacing: 0.5px; }
        .citation-item { background: rgba(0,0,0,0.2); border: 1px solid var(--border-color); border-radius: 8px; padding: 10px 14px; margin-bottom: 8px; font-size: 0.9rem; }
        .citation-item a { color: #818cf8; text-decoration: none; font-weight: 500; }
        .citation-item a:hover { text-decoration: underline; }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <div class="logo-badge">⚡ ResearchX AI Chrome Search</div>
            <h1>Google AI Mode Research Assistant</h1>
            <p>Intelligent multi-agent search powered by Gemini & CrewAI</p>
        </header>

        <div class="search-wrapper">
            <div class="search-box">
                <span>🔍</span>
                <input type="text" id="queryInput" class="search-input" placeholder="Ask anything... (e.g., 'When did AI start?' or 'Latest RAG techniques')" onkeydown="if(event.key==='Enter') performSearch()">
                <button class="search-btn" onclick="performSearch()">
                    <span>Search AI</span>
                </button>
            </div>
        </div>

        <div class="chips-row">
            <div class="chip" onclick="setQuery('When did AI start?')">💡 When did AI start?</div>
            <div class="chip" onclick="setQuery('Explain CrewAI Memory')">🤖 Explain CrewAI Memory</div>
            <div class="chip" onclick="setQuery('Latest RAG techniques')">🚀 Latest RAG techniques</div>
            <div class="chip" onclick="setQuery('OpenAI Responses API')">📖 OpenAI Responses API</div>
        </div>

        <div id="statusBox" class="status-box">
            <div class="spinner"></div> <span id="statusText">Analyzing query intent...</span>
        </div>

        <div id="resultCard" class="result-card">
            <div class="result-header">
                <div class="result-title" id="reportTitle">Research Report</div>
                <div class="export-actions">
                    <button class="action-btn" onclick="downloadExport('pdf')">📄 Download PDF</button>
                    <button class="action-btn" onclick="downloadExport('docx')">📝 Download DOCX</button>
                    <button class="action-btn" onclick="downloadExport('html')">🌐 Open HTML</button>
                </div>
            </div>
            <div id="markdownBody" class="markdown-body"></div>
            <div id="citationsContainer" class="citations-section" style="display:none;">
                <div class="citations-title">Web Sources & Citations</div>
                <div id="citationsList"></div>
            </div>
        </div>
    </div>

    <script>
        let currentResult = null;

        function setQuery(text) {
            document.getElementById('queryInput').value = text;
            performSearch();
        }

        async function performSearch() {
            const query = document.getElementById('queryInput').value.trim();
            if (!query) return;

            const statusBox = document.getElementById('statusBox');
            const resultCard = document.getElementById('resultCard');
            const statusText = document.getElementById('statusText');

            statusBox.style.display = 'block';
            resultCard.style.display = 'none';
            statusText.innerText = 'Routing query & initiating research agents...';

            try {
                const res = await fetch('/api/v1/research/query', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ user_id: 'web_chrome_user', query: query })
                });

                if (!res.ok) throw new Error('Search failed');

                currentResult = await res.json();
                
                document.getElementById('reportTitle').innerText = currentResult.title || 'Research Report';
                document.getElementById('markdownBody').innerHTML = marked.parse(currentResult.content_markdown || '');

                const citationsList = document.getElementById('citationsList');
                const citationsContainer = document.getElementById('citationsContainer');
                
                if (currentResult.citations && currentResult.citations.length > 0) {
                    citationsList.innerHTML = currentResult.citations.map(c => `
                        <div class="citation-item">
                            <a href="${c.url}" target="_blank">${c.title || c.url}</a>
                            <p style="color:#94a3b8; font-size:0.85rem; margin-top:4px;">${c.snippet || ''}</p>
                        </div>
                    `).join('');
                    citationsContainer.style.display = 'block';
                } else {
                    citationsContainer.style.display = 'none';
                }

                statusBox.style.display = 'none';
                resultCard.style.display = 'block';

            } catch (err) {
                statusText.innerText = '❌ Error executing research: ' + err.message;
            }
        }

        async function downloadExport(format) {
            if (!currentResult) return;
            const payload = {
                title: currentResult.title,
                content: currentResult.content_markdown,
                citations: currentResult.citations
            };

            if (format === 'html') {
                const res = await fetch('/api/v1/research/export/html', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(payload)
                });
                const htmlText = await res.text();
                const blob = new Blob([htmlText], { type: 'text/html' });
                const url = URL.createObjectURL(blob);
                window.open(url, '_blank');
            } else {
                const res = await fetch(`/api/v1/research/export/${format}`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(payload)
                });
                const blob = await res.blob();
                const a = document.createElement('a');
                a.href = URL.createObjectURL(blob);
                a.download = `${currentResult.title}.${format}`;
                a.click();
            }
        }
    </script>
</body>
</html>
"""

def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.PROJECT_NAME,
        description=settings.TAGLINE,
        version="1.0.0"
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.on_event("startup")
    def on_startup():
        init_db()
        db = SessionLocal()
        try:
            seed_default_sources(db)
        finally:
            db.close()

    @app.get("/", response_class=HTMLResponse)
    def root():
        return HTML_SEARCH_INTERFACE

    @app.get("/health")
    def health():
        return {"status": "ok", "service": "ResearchX AI", "bot": "running"}

    @app.post("/webhook")
    async def telegram_webhook(request: Request):
        try:
            update = await request.json()
            if not update:
                return {"status": "ok"}
            msg = update.get("message", {})
            if not msg:
                return {"status": "ok"}
            
            chat_id = msg.get("chat", {}).get("id")
            text = msg.get("text", "").strip()
            
            if not chat_id or not text:
                return {"status": "ok"}

            bot_token = settings.TELEGRAM_BOT_TOKEN or os.getenv("TELEGRAM_BOT_TOKEN") or "8018845417:AAEY3Lfceh45Er64Rd9GI7LSu9HTVzuDXTk"
            if not bot_token:
                return {"status": "ok"}

            def send_msg(txt):
                tg_url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
                for chunk in [txt[i:i+4000] for i in range(0, len(txt), 4000)]:
                    import requests as req
                    req.post(tg_url, json={"chat_id": chat_id, "text": chunk, "parse_mode": "Markdown"}, timeout=10)

            def process_message():
                try:
                    t_low = text.lower().strip()
                    if any(w in t_low for w in ["hi", "hello", "hey", "hii", "hai", "good morning", "vanakkam"]):
                        send_msg("👋 Hello! I'm *ResearchX AI Bot*.\n\nAsk me any research question or use:\n/kural — Thirukkural\n/market — Global market snapshot\n/stock RELIANCE — Live stock price\n/weather Arakkonam — Live weather")
                    elif text.startswith("/start") or text.startswith("/help"):
                        send_msg("🤖 *Welcome to ResearchX AI Bot!*\n\n/kural [num] — Thirukkural\n/market — Live global markets\n/stock SYMBOL — Live stock price\n/weather CITY — Live weather radar\n\nAsk any research question!")
                    else:
                        from app.agents.router_agent import classify_user_query
                        from app.agents.research_crew import generate_general_knowledge_report, run_multi_agent_research
                        send_msg("🔎 _Researching your query, please wait..._")
                        decision = classify_user_query(text)
                        if decision.requires_search:
                            res = run_multi_agent_research(text, decision.intent, decision.sources)
                        else:
                            res = generate_general_knowledge_report(text)
                        send_msg(f"📚 *{res.title}*\n\n{res.content_markdown}")
                except Exception as e:
                    print(f"Background processing error: {e}")
                    send_msg(f"❌ An error occurred: {e}")

            import threading
            thread = threading.Thread(target=process_message, daemon=True)
            thread.start()

        except Exception as e:
            print(f"Webhook processing error: {e}")

        return {"status": "ok"}

    app.include_router(api_router)
    return app

app = create_app()
