"""
GitHub Actions Script 1: Sends weather report at 6:00 AM IST daily
"""
import os
import requests
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
CITY = os.getenv("DEFAULT_CITY", "Arakkonam")

def geocode(city):
    headers = {"User-Agent": "AiResearcherBot/1.0"}
    try:
        r = requests.get(f"https://nominatim.openstreetmap.org/search?q={city}&format=json&limit=1", headers=headers, timeout=8).json()
        if r:
            return float(r[0]["lat"]), float(r[0]["lon"]), r[0]["display_name"].split(",")[0]
    except: pass
    try:
        r = requests.get(f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1&format=json", timeout=8).json()
        if "results" in r:
            return float(r["results"][0]["latitude"]), float(r["results"][0]["longitude"]), r["results"][0]["name"]
    except: pass
    return None, None, city

def send_telegram(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": CHAT_ID, "text": text, "parse_mode": "Markdown"})

def run():
    lat, lon, name = geocode(CITY)
    if lat is None:
        send_telegram(f"❌ Could not fetch weather for {CITY}.")
        return

    r = requests.get(f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max&timezone=Asia%2FKolkata", timeout=10)
    data = r.json()
    cw = data.get("current_weather", {})
    temp = cw.get("temperature", "--")
    wind = cw.get("windspeed", "--")

    daily = data.get("daily", {})
    max_t = daily.get("temperature_2m_max", ["--"])[0]
    min_t = daily.get("temperature_2m_min", ["--"])[0]
    rain_prob = daily.get("precipitation_probability_max", ["--"])[0]

    msg = (
        f"🌅 *Good Morning! Daily Weather Report*\n\n"
        f"📍 *{name}*\n\n"
        f"🌡️ Now: *{temp}°C*\n"
        f"🔺 High: {max_t}°C  |  🔻 Low: {min_t}°C\n"
        f"💨 Wind: {wind} km/h\n"
        f"🌧️ Rain Probability: {rain_prob}%\n\n"
        f"Have a great day! ☀️"
    )
    send_telegram(msg)
    print("Weather report sent!")

if __name__ == "__main__":
    run()
