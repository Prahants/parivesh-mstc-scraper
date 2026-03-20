import requests
from bs4 import BeautifulSoup
from collectors.base import BaseCollector
from models import MiningOpportunity
from typing import List
from datetime import datetime

class MstcCollector(BaseCollector):
    # MSTC often lists auctions on its home page and live auction sections
    # Using multiple URLs for broader coverage
    URLS = [
        "https://www.mstcindia.co.in/auctionhome/auction_home.jsp",
        "https://www.mstcecommerce.com/auctionhome/aucsearch/search.jsp"
    ]

    async def collect(self) -> List[MiningOpportunity]:
        opportunities = []
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        for url in self.URLS:
            try:
                response = requests.get(url, headers=headers, timeout=30)
                soup = BeautifulSoup(response.text, "html.parser")
                
                # Looking for links with mining keywords
                # MSTC lists auctions in various tables or marquee blocks
                links = soup.find_all("a")
                for link in links:
                    title = link.text.strip()
                    if not title: continue
                    
                    if any(keyword in title.lower() for keyword in ["mining", "mineral", "coal", "ore", "mine", "bauxite", "iron"]):
                        # Found a mining-related auction
                        href = link.get("href", "")
                        source_link = href if href.startswith("http") else f"https://www.mstcecommerce.com{href}"
                        
                        opportunities.append(MiningOpportunity(
                            company_name="MSTC Authority / Govt of India",
                            project_name=title,
                            location="India",
                            state="All India", 
                            mineral_type="Mining Resources",
                            project_type="e-Auction",
                            status="Pending Approval",
                            date=datetime.now().strftime("%Y-%m-%d"),
                            source=source_link
                        ))
                    
            except Exception as e:
                print(f"Error in MstcCollector for {url}: {e}")
            
        return opportunities
