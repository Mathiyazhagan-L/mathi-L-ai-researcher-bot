import random
import requests
from typing import Dict, Any, Optional

VERCEL_THIRUKKURAL_API_URL = "https://api-thirukkural.vercel.app/api"

def fetch_thirukkural(num: Optional[int] = None) -> Optional[Dict[str, Any]]:
    """
    Fetch Thirukkural by number (1-1330).
    If num is not provided or invalid, a random Kural (1-1330) is fetched.
    Uses updated Vercel Functions API endpoint: https://api-thirukkural.vercel.app/api?num=x
    """
    if num is None or not isinstance(num, int) or num < 1 or num > 1330:
        num = random.randint(1, 1330)

    try:
        response = requests.get(f"{VERCEL_THIRUKKURAL_API_URL}?num={num}", timeout=10)
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        print(f"Error fetching Thirukkural #{num}: {e}")
    
    return None

def format_thirukkural(kural_data: Dict[str, Any]) -> str:
    """
    Formats the Thirukkural data into a clean, human-readable string representation.
    """
    if not kural_data:
        return "❌ Could not fetch Thirukkural. Please try again later."
    
    num = kural_data.get("number", "")
    chap_tam = kural_data.get("chap_tam", "")
    chap_eng = kural_data.get("chap_eng", "")
    line1 = kural_data.get("line1", "")
    line2 = kural_data.get("line2", "")
    tam_exp = kural_data.get("tam_exp", "")
    eng_trans = kural_data.get("eng", "")
    eng_exp = kural_data.get("eng_exp", "")
    
    formatted = (
        f"📜 *திருக்குறள் / Thirukkural #{num}*\n"
        f"📖 *அதிகாரம் / Chapter:* {chap_tam} ({chap_eng})\n\n"
        f"✨ *குறள் / Kural:*\n"
        f"_{line1}_\n"
        f"_{line2}_\n\n"
        f"💡 *பொருள் / Tamil Meaning:*\n{tam_exp}\n\n"
        f"🌐 *English Translation:*\n{eng_trans}\n\n"
        f"📝 *English Explanation:*\n{eng_exp}"
    )
    return formatted
