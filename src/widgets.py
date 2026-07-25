import yfinance as yf
import requests

# Market tickers using direct Yahoo Finance API (faster than yfinance)
MARKET_TICKERS = {
    "S&P 500": ("^GSPC", "$"),
    "Nasdaq":  ("^IXIC", "$"),
    "NIFTY 50": ("^NSEI", "₹"),
    "Bitcoin": ("BTC-USD", "$"),
    "Gold":    ("GC=F", "$"),
}

def fetch_ticker_fast(symbol: str):
    """Direct Yahoo Finance v8 API — no yfinance overhead"""
    headers = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
    try:
        r = requests.get(
            f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}",
            headers=headers, timeout=8
        )
        if r.status_code != 200:
            return None, None
        meta = r.json().get("chart", {}).get("result", [{}])[0].get("meta", {})
        current = meta.get("regularMarketPrice")
        prev = meta.get("previousClose") or meta.get("chartPreviousClose")
        return current, prev
    except Exception:
        return None, None

def get_market_snapshot() -> str:
    lines = ["📈 *GLOBAL MARKETS*\n"]
    for name, (symbol, currency) in MARKET_TICKERS.items():
        current, prev = fetch_ticker_fast(symbol)
        if current is None:
            lines.append(f"❓ {name}: unavailable")
            continue
        if prev:
            change = current - prev
            pct = (change / prev) * 100
            trend = "🟢" if change >= 0 else "🔴"
            sign = "+" if change >= 0 else ""
            lines.append(f"{trend} *{name}*: {currency}{current:,.2f}  ({sign}{pct:.2f}%)")
        else:
            lines.append(f"📊 *{name}*: {currency}{current:,.2f}")
    return "\n".join(lines)

def geocode_city(city_name: str):
    """Try to find city coordinates. Uses Nominatim (OSM) first, then Open-Meteo as fallback."""
    headers = {"User-Agent": "AiResearcherBot/1.0"}
    
    # PRIMARY: OpenStreetMap Nominatim — best coverage for Indian cities
    try:
        nom_url = f"https://nominatim.openstreetmap.org/search?q={city_name}&format=json&limit=1"
        r = requests.get(nom_url, headers=headers, timeout=8).json()
        if r and len(r) > 0:
            return float(r[0]["lat"]), float(r[0]["lon"]), r[0].get("display_name", city_name).split(",")[0]
    except Exception:
        pass

    # FALLBACK: Open-Meteo geocoding
    try:
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city_name}&count=1&language=en&format=json"
        r = requests.get(geo_url, timeout=8).json()
        if "results" in r and len(r["results"]) > 0:
            res = r["results"][0]
            return float(res["latitude"]), float(res["longitude"]), res["name"]
    except Exception:
        pass

    return None, None, None


def get_weather_snapshot(custom_city: str = None) -> str:
    if custom_city:
        lat, lon, name = geocode_city(custom_city)
        if lat is not None:
            try:
                url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
                r = requests.get(url, timeout=10)
                if r.status_code == 200:
                    cw = r.json().get("current_weather", {})
                    temp = cw.get("temperature", "--")
                    windspeed = cw.get("windspeed", "--")
                    return (
                        f"🌦️ *Live Weather for {name}*\n\n"
                        f"🌡️ Temperature: *{temp}°C*\n"
                        f"💨 Wind Speed: *{windspeed} km/h*"
                    )
            except Exception as e:
                pass
        return f"❌ Could not find weather data for '*{custom_city}*'. Please check the spelling and try again.", 

    cities = {
        "Arakkonam": (13.0833, 79.6667),
        "New York": (40.71, -74.00),
        "London": (51.50, -0.12),
        "Tokyo": (35.68, 139.69),
        "Mumbai": (19.07, 72.87)
    }
    output = "🌤️ *GLOBAL WEATHER*\n"
    
    try:
        for city, (lat, lon) in cities.items():
            url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
            r = requests.get(url, timeout=10)
            if r.status_code == 200:
                cw = r.json().get("current_weather", {})
                temp = cw.get("temperature", "--")
                output += f"🏙️ {city}: {temp}°C\n"
    except Exception as e:
        print(f"Weather widget error: {e}")
        return ""
        
    return output
