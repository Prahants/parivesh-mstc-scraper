from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class MiningOpportunity(BaseModel):
    company_name: str = Field(..., description="Name of the company involved")
    project_name: str = Field(..., description="Name of the project")
    location: str = Field(..., description="Detailed location (district/area)")
    state: str = Field(..., description="State of the project")
    mineral_type: Optional[str] = Field(None, description="Type of mineral (e.g., Coal, Iron Ore)")
    project_type: str = Field(..., description="Type of activity (New Project / Auction / Contract / Clearance)")
    status: str = Field("Pending Approval", description="Current status of the opportunity")
    date: str = Field(..., description="Date of the announcement or clearance")
    source: str = Field(..., description="Original source link")

    class Config:
        json_schema_extra = {
            "example": {
                "company_name": "Coal India Limited",
                "project_name": "New Mine Expansion",
                "location": "Dhanbad",
                "state": "Jharkhand",
                "mineral_type": "Coal",
                "project_type": "Mining",
                "status": "Pending Approval",
                "date": "2026-03-20",
                "source": "https://parivesh.nic.in/..."
            }
        }
