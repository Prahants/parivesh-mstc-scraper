import asyncio
from playwright.async_api import async_playwright
from collectors.base import BaseCollector
from models import MiningOpportunity
from typing import List
from datetime import datetime

class PariveshCollector(BaseCollector):
    URL = "https://parivesh.nic.in/newupgrade/#/trackYourProposal"

    async def collect(self) -> List[MiningOpportunity]:
        opportunities = []
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context()
            page = await context.new_page()
            
            try:
                # Setting a longer timeout and waiting for network idle
                await page.goto(self.URL, wait_until="networkidle", timeout=60000)
                
                # Wait for the keyword search box to appear
                # Sometimes the placeholder is different or it's slow
                await page.wait_for_selector("input", timeout=45000)
                
                # Let's try to find an input that looks like a search box
                inputs = await page.query_selector_all("input")
                search_input = None
                for inp in inputs:
                    placeholder = await inp.get_attribute("placeholder")
                    if placeholder and ("Keyword" in placeholder or "Search" in placeholder):
                        search_input = inp
                        break
                
                if search_input:
                    await search_input.fill("Mining")
                    await page.keyboard.press("Enter")
                else:
                    # Fallback: Just click the Search button if it exists
                    search_btn = await page.query_selector("button:has-text('Search')")
                    if search_btn:
                        await search_btn.click()
                
                # Wait for results table
                # We'll wait up to 60s for the table cells to appear
                try:
                    await page.wait_for_selector("tbody tr", timeout=45000)
                except:
                    print("Timeout waiting for PARIVESH table rows. The search might have yielded no results.")
                    return opportunities

                rows = await page.query_selector_all("tbody tr")
                for row in rows:
                    cols = await row.query_selector_all("td")
                    if len(cols) >= 9:
                        project_name = await cols[3].inner_text()
                        location_state = await cols[4].inner_text()
                        company_name = await cols[5].inner_text()
                        submission_date_text = await cols[6].inner_text()
                        status = "Environmental Clearance (Pending Approval)"
                        
                        source_link_element = await cols[1].query_selector("a")
                        source_link = await source_link_element.get_attribute("href") if source_link_element else self.URL
                        
                        date_str = submission_date_text.replace("Date of Submission:", "").strip()
                        
                        opportunities.append(MiningOpportunity(
                            company_name=company_name.strip() or "Various",
                            project_name=project_name.strip(),
                            location=location_state.strip(),
                            state=location_state.split(",")[-1].strip() if "," in location_state else location_state.strip(),
                            mineral_type="Minerals",
                            project_type="Environmental Clearance",
                            status="Pending Approval",
                            date=date_str or datetime.now().strftime("%Y-%m-%d"),
                            source=source_link
                        ))
            except Exception as e:
                print(f"Error in PariveshCollector: {e}")
            finally:
                await browser.close()
                
        return opportunities
