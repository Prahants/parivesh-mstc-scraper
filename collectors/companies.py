import requests
from bs4 import BeautifulSoup
from collectors.base import BaseCollector
from models import MiningOpportunity
from typing import List
from datetime import datetime
from urllib.parse import urljoin

class CompanyCollector(BaseCollector):
    # Target companies and their press release URLs
    COMPANIES = {
        "ONGC": "https://www.ongcindia.com/wps/wcm/connect/en/media/press-releases/",
        "Oil India": "https://www.oil-india.com/Media/PressReleases",
        "Hindustan Zinc": "https://www.hzlindia.com/media/press-releases/"
    }

    async def collect(self) -> List[MiningOpportunity]:
        opportunities = []
        for company_name, url in self.COMPANIES.items():
            try:
                response = requests.get(url, timeout=20)
                soup = BeautifulSoup(response.text, "html.parser")
                
                # Simplified extraction for generic press release pages
                # This could be refined per-company if the structure is very different.
                # Usually look for <a> tags within a news/media block.
                
                # We'll look for mining-related keywords in the text
                links = soup.find_all("a")
                for link in links:
                    title = link.text.strip()
                    if any(kw in title.lower() for kw in ["mining", "exploration", "drilling", "bid", "project", "award"]):
                        # Found a mining-related announcement
                        href = link.get("href", "")
                        if href and not href.startswith("http"):
                            # Handle relative URLs
                            source_link = urljoin(url, href)
                        else:
                            source_link = href or url
                            
                        # Fallback to today's date if not found easily
                        published_date = datetime.now().strftime("%Y-%m-%d")
                        
                        opportunities.append(MiningOpportunity(
                            company_name=company_name,
                            project_name=title,
                            location="India",
                            state="India",
                            mineral_type="Minerals",
                            project_type="Announcement",
                            status="Pending Approval",
                            date=published_date,
                            source=source_link
                        ))
                        
            except Exception as e:
                print(f"Error scraping {company_name}: {e}")
                
        return opportunities
