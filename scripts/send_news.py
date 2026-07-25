"""
GitHub Actions Script 2: Sends Tech/AI news report at 8:00 AM IST daily
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
from src.fetchers import DataFetcher
from src.processor import DataProcessor
from src.scorer import Scorer
from src.summarizer import Summarizer
from src.delivery import DeliveryLogistics

load_dotenv()

def run():
    print("Fetching news...")
    items = DataFetcher().fetch_all()
    items = DataProcessor(threshold=0.8).deduplicate(items)
    items = Scorer().score_items(items, keep_top=100)
    items = Summarizer().process_items(items)

    header = "📰 *Daily Tech & AI Intelligence Report*\n\n"
    body = DeliveryLogistics().format_message(items, "")
    full_msg = header + body

    deliverer = DeliveryLogistics()
    deliverer.send_telegram(full_msg)
    print("News report sent!")

if __name__ == "__main__":
    run()
