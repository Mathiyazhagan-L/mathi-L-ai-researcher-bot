import os
from src.models import NewsItem
from typing import List
from google import genai
import json

class Summarizer:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        if self.api_key:
            self.client = genai.Client(api_key=self.api_key)
        else:
            self.client = None

    def process_items(self, items: List[NewsItem]) -> List[NewsItem]:
        if not self.client:
            print("No Gemini API Key found. Skipping summarization.")
            return items

        batch_size = 10
        for i in range(0, len(items), batch_size):
            batch = items[i:i + batch_size]
            
            # Construct a single prompt for the whole batch
            prompt = "Analyze the following tech news items and provide summaries for EACH. "
            prompt += "For each item, categorize it and explain 'what', 'why', and 'how' (if applicable).\n\n"
            
            for index, item in enumerate(batch):
                prompt += f"ITEM {index + 1}:\n"
                prompt += f"Title: {item.title}\n"
                prompt += f"Content: {item.description}\n\n"
            
            SUCCESS = False
            for retry in range(3):
                print(f"Processing summarization batch {i//batch_size + 1} of {len(items)//batch_size + 1} (Attempt {retry+1})...")
                try:
                    response = self.client.models.generate_content(
                        model='gemini-2.0-flash-lite',
                        contents=prompt
                    )
                    
                    try:
                        txt = response.text
                        if "```json" in txt:
                            txt = txt.split("```json")[1].split("```")[0].strip()
                        elif "```" in txt:
                            txt = txt.split("```")[1].strip()
                        
                        batch_data = json.loads(txt)
                        
                        # Map batch data back to items
                        for idx, data in enumerate(batch_data):
                            if idx < len(batch):
                                item = batch[idx]
                                item.category = data.get("category", "General")
                                item.summary_what = data.get("what", "")
                                item.summary_why = data.get("why", "")
                                item.summary_how = data.get("how", "")
                        SUCCESS = True
                        break # Exit retry loop
                    except (json.JSONDecodeError, Exception) as e:
                        print(f"Batch {i//batch_size} parsing error: {e}")
                except Exception as e:
                    if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                        wait_time = (retry + 1) * 30
                        print(f"⚠️ Rate limit hit! Waiting {wait_time} seconds before retry...")
                        import time
                        time.sleep(wait_time)
                    else:
                        print(f"Summarizer API error in batch {i//batch_size}: {e}")
                        break
            
            if not SUCCESS:
                print(f"Batch {i//batch_size + 1} failed after retries. Using titles only.")
                for item in batch:
                    item.category = "Tech"
                    item.summary_what = item.title

            import time
            time.sleep(30)  # Wait 30s between batches to cool down TPM/RPM
                
        return items
