"""
GitHub Actions Script 3: Sends stock market update at 9:30 AM IST daily
"""
import os
import requests
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

WATCHLIST = {
    "NIFTY 50":    ("^NSEI",        "₹"),
    "SENSEX":      ("^BSESN",       "₹"),
    "RELIANCE":    ("RELIANCE.NS",  "₹"),
    "TCS":         ("TCS.NS",       "₹"),
    "INFY":        ("INFY.NS",      "₹"),
    "Bitcoin":     ("BTC-USD",      "$"),
    "Gold":        ("GC=F",         "$"),
}

def fetch(symbol):
    headers = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
    try:
        r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}", headers=headers, timeout=10)
        if r.status_code != 200:
            return None
        meta = r.json().get("chart", {}).get("result", [{}])[0].get("meta", {})
        current = meta.get("regularMarketPrice")
        prev = meta.get("previousClose") or meta.get("chartPreviousClose")
        return (current, prev) if current else None
    except:
        return None

def send_telegram(text):
    chunks = [text[i:i+4000] for i in range(0, len(text), 4000)]
    for chunk in chunks:
        requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
            json={"chat_id": CHAT_ID, "text": chunk, "parse_mode": "Markdown"})

def run():
    lines = ["📊 *Morning Market Update*\n"]
    for name, (symbol, currency) in WATCHLIST.items():
        result = fetch(symbol)
        if not result:
            lines.append(f"❓ *{name}*: Data unavailable")
            continue
        current, prev = result
        if prev:
            change = current - prev
            pct = (change / prev) * 100
            trend = "🟢" if change >= 0 else "🔴"
            sign = "+" if change >= 0 else ""
            lines.append(f"{trend} *{name}*: {currency}{current:,.2f}  {sign}{pct:.2f}%")
        else:
            lines.append(f"📊 *{name}*: {currency}{current:,.2f}")

    lines.append("\n_Market data via Yahoo Finance_")
    send_telegram("\n".join(lines))
    print("Stock report sent!")

if __name__ == "__main__":
    run()
