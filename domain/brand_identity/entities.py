from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4


@dataclass
class BrandIdentity:
    """Simple brand identity entity"""
    id: UUID = field(default_factory=uuid4)
    brand_name: str = ""
