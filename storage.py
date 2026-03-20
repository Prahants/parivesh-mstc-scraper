import json
import os
from typing import List
from models import MiningOpportunity

class JsonStorage:
    def __init__(self, filepath: str = "opportunities.json"):
        self.filepath = filepath

    def save_opportunities(self, opportunities: List[MiningOpportunity]):
        # Load existing
        existing = self.load_opportunities()
        
        # Create a map for deduplication across sessions
        # Since we're just adding "pending" items, we can use project/company as key
        # We don't want to overwrite and lose "Approved" status if we had one.
        # But for this discovery engine, we'll keep it simple.
        
        # In a real app, I'd merge existing items and avoid overwriting 'status'
        # if it's not "Pending Approval".
        
        # For now, I'll just merge and ensure we don't have duplicates
        # and default to "Pending Approval" for new items.
        
        existing_keys = {(opp.project_name, opp.company_name) for opp in existing}
        new_items = []
        for opp in opportunities:
            if (opp.project_name, opp.company_name) not in existing_keys:
                new_items.append(opp)
        
        all_items = existing + new_items
        
        with open(self.filepath, "w") as f:
            json.dump([opp.dict() for opp in all_items], f, indent=4)
        
        print(f"Saved {len(new_items)} new opportunities to {self.filepath}.")

    def load_opportunities(self) -> List[MiningOpportunity]:
        if not os.path.exists(self.filepath):
            return []
        
        with open(self.filepath, "r") as f:
            try:
                data = json.load(f)
                return [MiningOpportunity(**item) for item in data]
            except (json.JSONDecodeError, TypeError):
                return []
