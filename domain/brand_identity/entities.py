from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4


@dataclass
class BrandIdentity:
    """Simple brand identity entity"""
    id: UUID = field(default_factory=uuid4)
    name: str = ""
    industry: str = ""
    colors: str = ""  # Simple string like "blue, white, orange"
    tagline: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    
    def is_valid(self) -> bool:
        """Check if brand identity has required fields"""
        return bool(self.name and self.industry and self.colors)