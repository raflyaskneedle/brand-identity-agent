from dataclasses import dataclass, field
from typing import List
from .entities import BrandIdentity


@dataclass
class BrandIdentityAggregate:
    """Simple aggregate for brand identity with business rules"""
    workspace_org_id: str
    brand_identity: BrandIdentity = field(default_factory=BrandIdentity)
    generation_history: List[str] = field(default_factory=list)
    
    def initialize_brand(self, name: str, industry: str) -> None:
        """Initialize a new brand identity"""
        if self.brand_identity.name:
            raise ValueError("Brand already initialized")
        
        self.brand_identity.name = name
        self.brand_identity.industry = industry
        self._add_to_history(f"Initialized brand '{name}' for {industry} industry")
    
    def set_colors(self, colors: str) -> None:
        """Set brand colors with validation"""
        self._validate_brand_exists()
        
        if not colors or colors.strip() == "":
            raise ValueError("Colors cannot be empty")
        
        self.brand_identity.colors = colors
        self._add_to_history("Updated colors")
    
    def set_tagline(self, tagline: str) -> None:
        """Set brand tagline with validation"""
        self._validate_brand_exists()
        
        if not tagline or tagline.strip() == "":
            raise ValueError("Tagline cannot be empty")
        
        self.brand_identity.tagline = tagline
        self._add_to_history("Updated tagline")
    
    def is_complete(self) -> bool:
        """Check if brand identity is complete"""
        return self.brand_identity.is_valid()
    
    def get_summary(self) -> dict:
        """Get brand summary"""
        return {
            "name": self.brand_identity.name,
            "industry": self.brand_identity.industry,
            "colors": self.brand_identity.colors,
            "tagline": self.brand_identity.tagline,
            "is_complete": self.is_complete(),
            "generation_steps": len(self.generation_history)
        }
    
    def _validate_brand_exists(self) -> None:
        """Validate brand has been initialized"""
        if not self.brand_identity.name:
            raise ValueError("Brand must be initialized first")
    
    def _add_to_history(self, action: str) -> None:
        """Add action to history"""
        self.generation_history.append(action)