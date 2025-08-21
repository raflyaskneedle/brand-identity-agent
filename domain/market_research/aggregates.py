from dataclasses import dataclass, field, asdict
from .entities import MarketResearch


@dataclass
class MarketResearchAggregate:
    """Simple aggregate for brand identity with business rules"""
    workspace_org_id: str
    market_research: MarketResearch = field(default_factory=MarketResearch)

    def __init__(self, workspace_org_id: str, market_research: MarketResearch) -> None:
        self.workspace_org_id = workspace_org_id
        self.market_research = market_research

    def to_dict(self) -> dict:
        return asdict(self)
