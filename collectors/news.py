import requests
from collectors.base import BaseCollector
from models import MiningOpportunity
from typing import List, Optional
from datetime import datetime

class NewsCollector(BaseCollector):
    # Using NewsAPI.org as example
    BASE_URL = "https://newsapi.org/v2/everything"

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
        self.queries = [
            "mining project India",
            "mining auction India",
            "environmental clearance mining"
        ]

    async def collect(self) -> List[MiningOpportunity]:
        opportunities = []
        if not self.api_key:
            print("NewsAPI Key not provided. Skipping NewsCollector.")
            return opportunities

        for query in self.queries:
            try:
                params = {
                    "q": query,
                    "apiKey": self.api_key,
                    "language": "en",
                    "sortBy": "publishedAt"
                }
                response = requests.get(self.BASE_URL, params=params, timeout=10)
                data = response.json()

                if data.get("status") == "ok":
                    for article in data.get("articles", []):
                        opportunities.append(MiningOpportunity(
                            company_name=article.get("author") or "Various",
                            project_name=article.get("title", ""),
                            location="India", # Based on query
                            state="All India",
                            mineral_type="Minerals", 
                            project_type="Mining Announcement",
                            status="Pending Approval",
                            date=article.get("publishedAt", "").split("T")[0],
                            source=article.get("url", "")
                        ))
            except Exception as e:
                print(f"Error in NewsCollector with query '{query}': {e}")

        return opportunities
