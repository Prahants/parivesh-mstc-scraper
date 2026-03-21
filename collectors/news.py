import requests
import xml.etree.ElementTree as ET
from collectors.base import BaseCollector
from models import MiningOpportunity
from typing import List, Optional
from datetime import datetime
from email.utils import parsedate_to_datetime

class NewsCollector(BaseCollector):
    # Using Google News RSS
    BASE_URL = "https://news.google.com/rss/search"

    def __init__(self, api_key: Optional[str] = None):
        # API Key no longer strictly required
        self.queries = [
            "mining project India",
            "mining contract India",
            "mining auction India",
            "environmental clearance mining India"
        ]

    async def collect(self) -> List[MiningOpportunity]:
        opportunities = []

        for query in self.queries:
            try:
                params = {
                    "q": query,
                    "hl": "en-IN",
                    "gl": "IN",
                    "ceid": "IN:en"
                }
                response = requests.get(self.BASE_URL, params=params, timeout=10)
                if response.status_code == 200:
                    root = ET.fromstring(response.content)
                    
                    for item in root.findall(".//item"):
                        title = item.findtext("title") or ""
                        link = item.findtext("link") or ""
                        pub_date_str = item.findtext("pubDate") or ""
                        source_tag = item.find("source")
                        source_name = source_tag.text if source_tag is not None else "Google News"
                        
                        # Try to parse date format: 'Fri, 20 Mar 2026 12:00:00 GMT'
                        try:
                            pub_date = parsedate_to_datetime(pub_date_str)
                            date_str = pub_date.strftime("%Y-%m-%d")
                        except Exception:
                            date_str = datetime.now().strftime("%Y-%m-%d")

                        opportunities.append(MiningOpportunity(
                            company_name=source_name,
                            project_name=title,
                            location="India",
                            state="All India",
                            mineral_type="Minerals", 
                            project_type="New Project",
                            status="Pending Approval",
                            date=date_str,
                            source=link
                        ))
            except Exception as e:
                print(f"Error in NewsCollector with query '{query}': {e}")

        return opportunities
