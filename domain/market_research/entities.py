from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4


@dataclass
class MarketResearch:
    """Simple brand identity entity"""
    id: UUID = field(default_factory=uuid4)
    brand_name: str = ""
    website_url: str = ""
    deep_research_output: str = ""
    category: str = ""
    sub_category: str = ""
    industry_vertical: str = ""
    markets: list[str] = ""
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
