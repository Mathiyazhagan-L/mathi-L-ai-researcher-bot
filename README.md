# 🤖 ResearchX AI — Telegram Intelligence Bot

[![Telegram Bot](https://img.shields.io/badge/Telegram-@Codespwan__bot-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/Codespwan_bot)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Gemini 2.5](https://img.shields.io/badge/Google%20Gemini-2.5%20Flash-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev)

**ResearchX AI** is an intelligent, multi-agent AI Telegram assistant powered by **Google Gemini 2.5 Flash**, **LangChain**, and **CrewAI**. It delivers real-time web research, stock market snapshots, weather forecasts, AI tech news digests, and daily Thirukkural in under **5 seconds**.

---

## 📱 Connect via Telegram

Start interacting with the bot immediately on Telegram:

| **Direct Telegram Bot Link** | **Scan QR Code to Open** |
| :---: | :---: |
| 🚀 **[https://t.me/Codespwan_bot](https://t.me/Codespwan_bot)** <br> handle: `@Codespwan_bot` | <img src="assets/telegram_qr.png" width="230" alt="Telegram Bot QR Code"> |

---

## ✨ Features & Bot Commands

| Command | Description | Example |
| :--- | :--- | :--- |
| `/start` | Bot welcome menu and command guide | `/start` |
| `/kural [NUM]` | Daily or specific Thirukkural (Tamil & English) | `/kural 1` |
| `/news` | AI-summarized daily tech news report | `/news` |
| `/market` | Live global stock market snapshot | `/market` |
| `/stock SYMBOL` | Real-time stock prices (Indian & US stocks) | `/stock RELIANCE` or `/stock AAPL` |
| `/weather [CITY]` | Live weather radar reports (GPS location or City) | `/weather Arakkonam` |
| `[Ask Anything]` | Multi-agent web research with live source citations | `Explain RAG in AI` |

---

## 🏗️ Architecture & Processing Flow

```mermaid
graph TD
    User([Telegram User]) --> Bot[Telegram Bot Handler]
    Bot --> Router{Intent Classifier}
    
    Router -->|Factual Query| LLM[Gemini 2.5 Flash]
    Router -->|Deep Research| ParallelEngine[Parallel Multi-Source Engine]
    
    subgraph "Concurrent Search & Web Scraping (< 5s)"
        ParallelEngine --> DDG[DuckDuckGo Search]
        ParallelEngine --> Wiki[Wikipedia API]
        ParallelEngine --> ArXiv[arXiv API]
        ParallelEngine --> Scraper[Fast Parallel Web Scraper]
    end
    
    DDG --> Writer[Senior Writer Agent]
    Wiki --> Writer
    ArXiv --> Writer
    Scraper --> Writer
    
    Writer --> Response[Formatted Markdown Report + Source Links]
    LLM --> Response
    
    Response --> User
```

---

## 🛠️ Local Setup & Running the Server

### 1. Clone & Install
```bash
git clone https://github.com/your-username/researchx-ai.git
cd researchx-ai
pip install -r requirements.txt
```

### 2. Configure Environment (`.env`)
Create a `.env` file in the project root:
```env
DEFAULT_LLM_PROVIDER="gemini"
GEMINI_API_KEY="your_gemini_api_key_here"
TELEGRAM_BOT_TOKEN="8018845417:AAEY3Lfceh45Er64Rd9GI7LSu9HTVzuDXTk"
TELEGRAM_CHAT_ID="8163561729"
```

### 3. Run the Bot & Server
To launch both the FastAPI backend and the Telegram Bot polling daemon:
```bash
python main.py
```

- **Interactive Swagger Docs**: `http://localhost:8000/docs`
- **Telegram Bot**: Active and responding to `@Codespwan_bot`

---

## 📄 License

Distributed under the MIT License.
