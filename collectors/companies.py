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

    NEGATIVE_KEYWORDS = [
        "award", "recognitions", "csr", "about us", "service", 
        "dividend", "quarterly", "financial", "meeting", "board"
    ]

    async def collect(self) -> List[MiningOpportunity]:
        opportunities = []
        for company_name, url in self.COMPANIES.items():
            try:
                response = requests.get(url, timeout=20)
                soup = BeautifulSoup(response.text, "html.parser")
                
                links = soup.find_all("a")
                for link in links:
                    title = link.text.strip()
                    lower_title = title.lower()
                    
                    if not title:
                        continue
                        
                    # Strict filtering against negative keywords
                    if any(neg in lower_title for neg in self.NEGATIVE_KEYWORDS):
                        continue
                        
                    if any(kw in lower_title for kw in ["mining", "exploration", "drilling", "bid", "project", "block", "contract"]):
                        # Found a valid business opportunity
                        href = link.get("href", "")
                        if href and not href.startswith("http"):
                            source_link = urljoin(url, href)
                        else:
                            source_link = href or url
                            
                        published_date = datetime.now().strftime("%Y-%m-%d")
                        
                        opportunities.append(MiningOpportunity(
                            company_name=company_name,
                            project_name=title,
                            location="India",
                            state="India",
                            mineral_type="Minerals",
                            project_type="New Project",
                            status="Pending Approval",
                            date=published_date,
                            source=source_link
                        ))
                        
            except Exception as e:
                print(f"Error scraping {company_name}: {e}")
                
        return opportunities
