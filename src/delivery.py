import os
import requests
from src.models import NewsItem
from typing import List
from collections import defaultdict

class DeliveryLogistics:
    def __init__(self):
        self.bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
        self.chat_id = os.getenv("TELEGRAM_CHAT_ID")

    def format_message(self, items: List[NewsItem], widgets: str = "") -> str:
        if not items and not widgets:
            return "No important news today!"

        grouped = defaultdict(list)
        for item in items:
            cat = item.category or "General"
            grouped[cat].append(item)

        msg_blocks = []
        if widgets:
            msg_blocks.append(widgets)
            msg_blocks.append("---")
            
        for cat, cat_items in grouped.items():
            msg_blocks.append(f"🔴 *{cat.upper()}*")
            for item in cat_items:
                block = f"🔥 *{item.title}*\n"
                if item.summary_what:
                    block += f"What: {item.summary_what}\n"
                if item.summary_why:
                    block += f"Why: {item.summary_why}\n"
                if item.summary_how and item.summary_how != "N/A":
                    block += f"Use: {item.summary_how}\n"
                
                block += f"\n🔗 [Official Link]({item.url})"
                if item.github_url:
                    block += f"\n🐙 [GitHub]({item.github_url})"
                if item.reddit_url:
                    block += f"\n💬 [Reddit]({item.reddit_url})"
                if item.video_url:
                    block += f"\n🎥 [Video]({item.video_url})"
                
                msg_blocks.append(block)
                msg_blocks.append("---")
        
        return "\n\n".join(msg_blocks)

    def send_telegram(self, message: str):
        if not self.bot_token or not self.chat_id:
            print("Telegram credentials missing. Outputting to console:")
            print(message.encode('cp1252', errors='replace').decode('cp1252'))
            return

        chunks = [message[i:i + 4000] for i in range(0, len(message), 4000)]
        for chunk in chunks:
            url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
            payload = {
                "chat_id": self.chat_id,
                "text": chunk,
                "parse_mode": "Markdown"
            }
            try:
                response = requests.post(url, json=payload)
                if not response.ok:
                    print(f"Telegram error: {response.text}")
            except Exception as e:
                print(f"Error sending message: {e}")
