from abc import ABC, abstractmethod
from typing import List
from models import MiningOpportunity

class BaseCollector(ABC):
    @abstractmethod
    async def collect(self) -> List[MiningOpportunity]:
        pass
