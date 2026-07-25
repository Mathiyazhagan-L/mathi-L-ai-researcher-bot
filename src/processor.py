from src.models import NewsItem
from typing import List
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class DataProcessor:
    def __init__(self, threshold: float = 0.8):
        self.threshold = threshold

    def deduplicate(self, items: List[NewsItem]) -> List[NewsItem]:
        if not items:
            return []
            
        texts = [f"{item.title} {item.description}" for item in items]
        vectorizer = TfidfVectorizer(stop_words='english')
        
        try:
            tfidf_matrix = vectorizer.fit_transform(texts)
            cosine_sim = cosine_similarity(tfidf_matrix)
        except ValueError:
            return items

        keep_indices = set(range(len(items)))
        
        for i in range(len(items)):
            if i not in keep_indices:
                continue
            for j in range(i + 1, len(items)):
                if j in keep_indices and cosine_sim[i, j] > self.threshold:
                    keep_indices.remove(j)
                    
        return [items[i] for i in sorted(keep_indices)]
