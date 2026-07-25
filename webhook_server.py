"""
Render Webhook Server - Handles all real-time user interactions 24/7
Telegram sends updates to this server via webhook instead of polling
"""
import os
import requests
from flask import Flask, request, jsonify
from dotenv import load_dotenv
from src.widgets import get_market_snapshot, get_weather_snapshot, geocode_city
from src.fetchers import DataFetcher
from src.processor import DataProcessor
from src.scorer import Scorer
from src.summarizer import Summarizer
from src.delivery import DeliveryLogistics

load_dotenv()

app = Flask(__name__)
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
BASE_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

# ---------- Telegram API helpers ----------

def send_message(chat_id, text, parse_mode="Markdown"):
    chunks = [text[i:i+4000] for i in range(0, len(text), 4000)]
    for chunk in chunks:
        requests.post(f"{BASE_URL}/sendMessage", json={
            "chat_id": chat_id,
            "text": chunk,
            "parse_mode": parse_mode
        })

def send_location_button(chat_id):
    keyboard = {
        "keyboard": [[{"text": "📍 Share My Location", "request_location": True}]],
        "resize_keyboard": True,
        "one_time_keyboard": True
    }
    requests.post(f"{BASE_URL}/sendMessage", json={
        "chat_id": chat_id,
        "text": "🌍 *Weather Check*\n\nTap the button below to share your GPS location!",
        "parse_mode": "Markdown",
        "reply_markup": keyboard
    })

def remove_keyboard(chat_id, text):
    requests.post(f"{BASE_URL}/sendMessage", json={
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "Markdown",
        "reply_markup": {"remove_keyboard": True}
    })

# ---------- Stock helpers ----------

INDIAN_STOCKS = {
    "RELIANCE","TCS","INFY","WIPRO","HCLTECH","HDFC","HDFCBANK",
    "ICICIBANK","SBIN","AXISBANK","KOTAKBANK","BAJFINANCE","LT",
    "SUNPHARMA","ONGC","NTPC","POWERGRID","ITC","NESTLEIND",
    "MARUTI","TATAMOTORS","TATASTEEL","JSWSTEEL","HINDALCO",
    "ULTRACEMCO","TITAN","ASIANPAINT","BRITANNIA","DRREDDY",
    "CIPLA","ADANIPORTS","ADANIENT","BAJAJFINSV","INDUSINDBK",
    "M&M","HEROSMOTOCO","EICHERMOT","TECHM","DIVISLAB","SHREECEM"
}

def normalize_symbol(symbol):
    sym = symbol.upper().strip()
    if "." in sym:
        is_indian = sym.endswith(".NS") or sym.endswith(".BO")
        return sym, "₹" if is_indian else "$"
    if sym in INDIAN_STOCKS:
        return f"{sym}.NS", "₹"
    if sym.isalpha() and 2 <= len(sym) <= 10:
        return f"{sym}.NS", "₹"
    return sym, "$"

def fetch_stock(symbol):
    headers = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
    try:
        r = requests.get(url, headers=headers, timeout=10)
        if r.status_code != 200:
            return None
        meta = r.json().get("chart", {}).get("result", [{}])[0].get("meta", {})
        current = meta.get("regularMarketPrice")
        prev = meta.get("previousClose") or meta.get("chartPreviousClose")
        if current is None:
            return None
        return {"current": current, "prev_close": prev, "symbol": symbol}
    except Exception:
        return None

# ---------- Command Handlers ----------

def handle_start(chat_id):
    send_message(chat_id,
        "🤖 *Welcome to AI Researcher Bot!*\n\n"
        "Available Commands:\n"
        "/news — AI-summarized tech news\n"
        "/market — Live global markets\n"
        "/weather — Live weather (GPS or city)\n"
        "/stock SYMBOL — Live stock price\n"
        "/kural [NUM] — Daily or specific Thirukkural\n\n"
        "Examples:\n"
        "`/stock RELIANCE` — Indian stock\n"
        "`/stock AAPL` — US stock\n"
        "`/weather Arakkonam` — City weather\n"
        "`/kural 1` — Thirukkural #1"
    )

def handle_market(chat_id):
    send_message(chat_id, "Fetching live global markets... 📊")
    send_message(chat_id, get_market_snapshot())

def handle_weather(chat_id, city=None):
    if city:
        send_message(chat_id, f"Checking live radar for *{city}*... 🌍")
        send_message(chat_id, get_weather_snapshot(custom_city=city))
    else:
        send_location_button(chat_id)

def handle_location(chat_id, lat, lon):
    try:
        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
        r = requests.get(url, timeout=10)
        cw = r.json().get("current_weather", {})
        temp = cw.get("temperature", "--")
        wind = cw.get("windspeed", "--")
        remove_keyboard(chat_id,
            f"🌦 *Weather Report*\n\n"
            f"📍 Your Location\n"
            f"🌡 Temperature: *{temp}°C*\n"
            f"💨 Wind: *{wind} km/h*"
        )
    except Exception as e:
        send_message(chat_id, "❌ Could not fetch weather. Try `/weather CityName`.")

def handle_stock(chat_id, raw):
    if not raw:
        send_message(chat_id,
            "📈 Usage: `/stock SYMBOL`\n\n"
            "Examples:\n`/stock RELIANCE`\n`/stock AAPL`\n`/stock BTC-USD`")
        return
    symbol, currency = normalize_symbol(raw)
    send_message(chat_id, f"🔍 Fetching *{symbol}*...", )
    data = fetch_stock(symbol)
    if data is None and currency == "₹":
        data = fetch_stock(raw.upper())
        if data:
            symbol, currency = raw.upper(), "$"
    if not data:
        send_message(chat_id, f"❌ Could not find data for *{raw.upper()}*. Check symbol and retry.")
        return
    current, prev = data["current"], data["prev_close"]
    if prev:
        change = current - prev
        pct = (change / prev) * 100
        trend = "🟢" if change >= 0 else "🔴"
        sign = "+" if change >= 0 else ""
        change_str = f"{sign}{change:.2f} ({sign}{pct:.2f}%)"
    else:
        trend, change_str = "📊", "N/A"
    send_message(chat_id,
        f"📈 *Stock Update*\n\n"
        f"🏢 *{symbol}*\n"
        f"💰 Price: {currency}{current:,.2f}\n"
        f"{trend} Change: {change_str}"
    )

def handle_news(chat_id):
    send_message(chat_id, "Gathering AI-summarized tech news... This takes ~3 mins. Hang tight! 🚀")
    fetcher = DataFetcher()
    items = fetcher.fetch_all()
    from src.processor import DataProcessor
    items = DataProcessor(threshold=0.8).deduplicate(items)
    items = Scorer().score_items(items, keep_top=15)
    items = Summarizer().process_items(items)
    msg = DeliveryLogistics().format_message(items, "")
    send_message(chat_id, msg)

def handle_chat(chat_id, text):
    t = text.lower().strip()
    if any(w in t for w in ["your name","who are you","what are you","what is your name"]):
        send_message(chat_id, "👋 I'm *Ai Researcher* — your AI-powered daily tech intelligence bot!")
    elif any(w in t for w in ["hi","hello","hey","hii","hai","good morning","vanakkam"]):
        send_message(chat_id,
            "👋 Hello! I'm *Ai Researcher Bot*.\n\n"
            "📰 /news | 📈 /market | 🌤️ /weather | 💹 /stock")
    elif any(w in t for w in ["thanks","thank you","thx","great","nice","awesome"]):
        send_message(chat_id, "😊 You're welcome! Daily report drops at *6 AM, 8 AM & 9:30 AM* automatically!")
    elif "weather" in t:
        send_message(chat_id, "🌤️ Use `/weather` or `/weather Arakkonam` for specific city!")
    elif any(w in t for w in ["market","stock","nifty","sensex","bitcoin","crypto"]):
        send_message(chat_id, "📈 Use `/market` for global snapshot or `/stock RELIANCE` for a specific stock!")
    elif "news" in t:
        send_message(chat_id, "📰 Use `/news` to get the latest AI-summarized tech report!")
    else:
        # Try as city name
        try:
            lat, lon, name = geocode_city(t)
            if lat:
                url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
                r = requests.get(url, timeout=8)
                cw = r.json().get("current_weather", {})
                temp = cw.get("temperature","--")
                wind = cw.get("windspeed","--")
                send_message(chat_id,
                    f"🌦️ *Live Weather for {name}*\n\n"
                    f"🌡️ Temperature: *{temp}°C*\n"
                    f"💨 Wind Speed: *{wind} km/h*\n\n"
                    f"_Tip: Next time use `/weather {name}` directly!_")
                return
        except Exception:
            pass
        send_message(chat_id,
            "🤖 I'm *Ai Researcher*!\n\n"
            "📰 /news | 📈 /market | 🌤️ /weather | 💹 /stock SYMBOL")

# ---------- Webhook Entry Point ----------

@app.route("/", methods=["GET"])
def index():
    return jsonify({"status": "Ai Researcher Bot is running!"})

@app.route(f"/webhook", methods=["POST"])
def webhook():
    update = request.get_json()
    if not update:
        return "ok", 200

    msg = update.get("message", {})
    if not msg:
        return "ok", 200

    chat_id = msg.get("chat", {}).get("id")

    # Handle shared location
    if "location" in msg:
        lat = msg["location"]["latitude"]
        lon = msg["location"]["longitude"]
        handle_location(chat_id, lat, lon)
        return "ok", 200

    text = msg.get("text", "")
    if not text:
        return "ok", 200

    if text.startswith("/start") or text.startswith("/help"):
        handle_start(chat_id)
    elif text.startswith("/market"):
        handle_market(chat_id)
    elif text.startswith("/weather"):
        parts = text.split(" ", 1)
        handle_weather(chat_id, city=parts[1].strip() if len(parts) > 1 else None)
    elif text.startswith("/stock"):
        parts = text.split(" ", 1)
        handle_stock(chat_id, parts[1].strip() if len(parts) > 1 else None)
    elif text.startswith("/news"):
        handle_news(chat_id)
    elif text.startswith("/kural") or text.startswith("/thirukkural"):
        parts = text.split(" ", 1)
        num_arg = None
        if len(parts) > 1 and parts[1].strip().isdigit():
            num_arg = int(parts[1].strip())
        from app.tools.thirukkural import fetch_thirukkural, format_thirukkural
        data = fetch_thirukkural(num_arg)
        send_message(chat_id, format_thirukkural(data))
    else:
        handle_chat(chat_id, text)

    return "ok", 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
