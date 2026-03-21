import json
import re
from typing import List, Dict
import difflib

def load_data(filepath: str) -> List[Dict]:
    with open(filepath, 'r') as f:
        return json.load(f)

def save_data(data: List[Dict], filepath: str):
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=4)

NEGATIVE_KEYWORDS = [
    "award", "awards", "recognition", "csr", "about", 
    "services", "operations", "contracts list", 
    "registration", "supplier notice", "accolades",
    "dividend", "quarterly", "financial", "meeting",
    "internal notice", "general info"
]

KNOWN_PUBLISHERS = [
    "Business Standard", "Times of India", "The Economic Times", "Eastern Mirror",
    "Sarkaritel.com", "News On AIR", "DD News", "InvestyWise", "TradingView",
    "marketscreener.com", "Construction World", "Autocar Professional",
    "Machine Maker", "Goodreturns", "Observer Voice", "MSN", "Devdiscourse",
    "DeshGujarat", "Google News", "The Hindu", "Livemint", "Financial Express"
]

COMPANIES_LIST = ["JSW Steel", "UCIL", "Oil India", "Hindustan Zinc", "ONGC", "Coal India", "Tata Steel", "Vedanta", "NMDC"]

LOCATIONS_MAP = {
    "Mozambique": "International",
    "Australia": "International",
    "Rajasthan": "Rajasthan",
    "Chhattisgarh": "Chhattisgarh",
    "Gujarat": "Gujarat",
    "Jharkhand": "Jharkhand",
    "Odisha": "Odisha",
    "Karnataka": "Karnataka",
    "Madhya Pradesh": "Madhya Pradesh",
    "Maharashtra": "Maharashtra",
    "Goa": "Goa"
}

MINERALS = ["Coal", "Iron Ore", "Uranium", "Bauxite", "Copper", "Zinc", "Gold", "Sand", "Limestone", "Lithium"]

def is_relevant(title: str) -> bool:
    title_lower = title.lower()
    if any(neg in title_lower for neg in NEGATIVE_KEYWORDS):
        return False
    return True

def clean_title(title: str) -> str:
    # Remove publisher suffix e.g. " - Business Standard"
    cleaned = re.sub(r'\s*-\s*.*$', '', title)
    return cleaned.strip()

def extract_company(title: str, current_company: str) -> str:
    title_clean = clean_title(title)
    
    # Try to find known companies in the title
    for comp in COMPANIES_LIST:
        if comp.lower() in title_clean.lower():
            return comp
            
    # If government related
    title_lower = title_clean.lower()
    if any(kw in title_lower for kw in ["auction", "mineral block", "ministry", "govt", "tender", "sale of", "state's", "department"]):
        return "Ministry of Mines (India)"
        
    # If currently a news publisher or unknown, we don't know the company. Mark for dropping.
    if current_company in KNOWN_PUBLISHERS or current_company == "Unknown" or current_company == "Google News" or current_company == "Various":
        return "DROP"
        
    if current_company.lower() in ["no", "the", "a", "an"]:
        return "DROP"
        
    return current_company

def is_high_quality(opp: Dict) -> bool:
    title = opp["project_name"]
    # Check incomplete title
    if len(title.split()) < 4 or len(title) < 15:
        return False
        
    # Check broken ending like "through E" or "first low" which indicates truncated scrapes
    if title.endswith(" E") or title.endswith("low") or title.endswith("..."):
        return False
        
    # Check invalid company
    if opp["company_name"] == "DROP" or opp["company_name"] == "Unknown":
        return False
        
    return True

def extract_location(title: str, current_loc: str, current_state: str):
    if current_state in ["All India", "India", "Unknown"]:
        for loc, state in LOCATIONS_MAP.items():
            if loc.lower() in title.lower():
                return loc, state
    # If state is still All India, refine to India
    if current_state == "All India":
        current_state = "India"
    return current_loc, current_state

def extract_mineral(title: str, current_mineral: str) -> str:
    title_lower = title.lower()
    for min_type in MINERALS:
        if min_type.lower() in title_lower:
            return min_type
            
    if "sand" in title_lower:
        return "Sand"
    return current_mineral if current_mineral and current_mineral != "Minerals" else "Minerals"

def classify_project_and_status(title: str):
    title_lower = title.lower()
    project_type = "New Project"
    status = "Announced"
    
    if "auction" in title_lower or "block" in title_lower or "tender" in title_lower or "proposal" in title_lower:
        project_type = "Auction"
        status = "Tender Open"
    elif "contract" in title_lower or "agreement" in title_lower or "signed" in title_lower:
        project_type = "Contract"
        status = "Announced"
    elif "clearance" in title_lower or "approval" in title_lower:
        project_type = "Clearance"
        if "no environmental clearance" in title_lower:
             status = "Announced"
        else:
             status = "Approved"
    elif "exploration" in title_lower:
        project_type = "New Project"
        
    return project_type, status

def deduplicate(opportunities: List[Dict]) -> List[Dict]:
    unique_opps = []
    
    for opp in opportunities:
        is_duplicate = False
        opp_title_lower = opp["project_name"].lower()
        
        for u_opp in unique_opps:
            u_title_lower = u_opp["project_name"].lower()
            
            # Check title similarity via SequenceMatcher
            similarity = difflib.SequenceMatcher(None, opp_title_lower, u_title_lower).ratio()
            
            # Semantic topic matching
            is_same_topic = ("200 mineral" in opp_title_lower and "200 mineral" in u_title_lower)
            is_same_topic = is_same_topic or ("jsw steel" in opp_title_lower and "mozambique" in opp_title_lower and "jsw steel" in u_title_lower and "mozambique" in u_title_lower)
            is_same_topic = is_same_topic or ("ucil" in opp_title_lower and "uranium" in opp_title_lower and "ucil" in u_title_lower and "uranium" in u_title_lower)
            is_same_topic = is_same_topic or (opp["company_name"] == u_opp["company_name"] and opp["project_type"] == u_opp["project_type"] and similarity > 0.4)
            
            if similarity > 0.5 or is_same_topic:
                is_duplicate = True
                break
                
        if not is_duplicate:
            unique_opps.append(opp)
            
    # Keep only top 4-8
    return unique_opps[:8]

def refine_opportunities(filepath: str):
    data = load_data(filepath)
    
    refined = []
    for item in data:
        raw_title = item.get("project_name", "")
        clean_t = clean_title(raw_title)
        
        if not is_relevant(clean_t):
            continue
            
        company = extract_company(clean_t, item.get("company_name", "Unknown"))
        loc, state = extract_location(clean_t, item.get("location", "India"), item.get("state", "India"))
        mineral = extract_mineral(clean_t, item.get("mineral_type", "Minerals"))
        ptype, status = classify_project_and_status(clean_t)
        
        opp = {
            "company_name": company,
            "project_name": clean_t,
            "location": loc,
            "state": state,
            "mineral_type": mineral,
            "project_type": ptype,
            "status": status,
            "date": item.get("date", ""),
            "source": item.get("source", "")
        }
        
        # Final quality check
        if is_high_quality(opp):
            refined.append(opp)
            
    final_data = deduplicate(refined)
    save_data(final_data, filepath)
    print(f"Refinement complete. Remaining opportunities: {len(final_data)}")

if __name__ == "__main__":
    refine_opportunities("opportunities.json")
