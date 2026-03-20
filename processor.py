from typing import List
from models import MiningOpportunity

class DataProcessor:
    MINING_KEYWORDS = [
        "mining", "mine", "mineral", "coal", "iron ore", 
        "bauxite", "drilling", "exploration", "quarry",
        "beneficiation", "blast", "excavation", "auction"
    ]

    def process(self, opportunities: List[MiningOpportunity]) -> List[MiningOpportunity]:
        # Filter mining-related
        filtered = [opp for opp in opportunities if self._is_mining_related(opp)]
        
        # Deduplicate based on project name and company name
        seen = set()
        deduplicated = []
        for opp in filtered:
            key = (opp.project_name.lower().strip(), opp.company_name.lower().strip())
            if key not in seen:
                seen.add(key)
                deduplicated.append(opp)
                
        return deduplicated

    def _is_mining_related(self, opp: MiningOpportunity) -> bool:
        content = f"{opp.project_name} {opp.company_name} {opp.location} {opp.mineral_type or ''}".lower()
        return any(keyword in content for keyword in self.MINING_KEYWORDS)
