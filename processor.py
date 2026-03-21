from typing import List
from models import MiningOpportunity
from datetime import datetime, timedelta

class DataProcessor:
    REQUIRED_SIGNALS = [
        "project", "auction", "block", "exploration", "contract",
        "approval", "signed", "agreement", "tenders", "clearance"
    ]
    
    MINERAL_KEYWORDS = [
        "coal", "iron ore", "bauxite", "copper", "zinc", "gold", 
        "limestone", "manganese", "lead", "diamond", "lignite"
    ]
    
    STATE_KEYWORDS = [
        "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", 
        "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka", 
        "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram", 
        "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", 
        "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal"
    ]

    def process(self, opportunities: List[MiningOpportunity]) -> List[MiningOpportunity]:
        # Date filtering (last 10 days)
        ten_days_ago = datetime.now() - timedelta(days=10)
        recent_opportunities = []
        for opp in opportunities:
            try:
                opp_date = datetime.strptime(opp.date[:10], "%Y-%m-%d")
                if opp_date >= ten_days_ago:
                    recent_opportunities.append(opp)
            except ValueError:
                # If date is invalid, keep it just in case
                recent_opportunities.append(opp)
                
        # Filter by required signals
        filtered = [opp for opp in recent_opportunities if self._has_required_signals(opp)]
        
        # Inference & Deduplication
        seen = set()
        deduplicated = []
        for opp in filtered:
            # Inference
            full_text = f"{opp.project_name} {opp.company_name} {opp.location} {opp.mineral_type or ''}".lower()
            
            if not opp.mineral_type or opp.mineral_type == "Minerals":
                for min_kw in self.MINERAL_KEYWORDS:
                    if min_kw in full_text:
                        opp.mineral_type = min_kw.title()
                        break
                        
            if not opp.state or opp.state == "India" or opp.state == "All India":
                for state_kw in self.STATE_KEYWORDS:
                    if state_kw.lower() in full_text:
                        opp.state = state_kw
                        break

            # Always ensure "Pending Approval"
            opp.status = "Pending Approval"

            # Deduplication key
            key = (opp.project_name.lower().strip(), opp.company_name.lower().strip())
            if key not in seen:
                seen.add(key)
                deduplicated.append(opp)
                
        return deduplicated

    def _has_required_signals(self, opp: MiningOpportunity) -> bool:
        content = f"{opp.project_name} {opp.company_name} {opp.location}".lower()
        return any(signal in content for signal in self.REQUIRED_SIGNALS)
