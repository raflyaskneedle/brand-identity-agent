from pydantic import BaseModel, Field
from typing import Optional, List
from uuid import UUID
from datetime import datetime
from infrastructure.agents.market_analyst_agent import MarketResearchData

class GenerateBrandRequest(BaseModel):
    """Request to generate a new brand identity from website URL"""
    website_url: str = Field(..., description="Company website URL for A2A research workflow")


class WebsiteResearchRequest(BaseModel):
    """Request to research a company from website URL"""
    website_url: str = Field(..., description="Company website URL to research")


class ResearchOutput(BaseModel):
    """Output from deep research agent"""
    company_name: str = Field(..., description="Extracted company name")
    industry: str = Field(..., description="Detected industry category")
    company_description: str = Field(..., description="Company description/about")
    target_audience: Optional[str] = Field(None, description="Target audience information")
    key_values: List[str] = Field(default_factory=list, description="Company values/mission")
    products_services: List[str] = Field(default_factory=list, description="Main products/services")
    competitive_advantages: List[str] = Field(default_factory=list, description="Unique selling points")
    website_tone: Optional[str] = Field(None, description="Overall tone/personality from website")


class BrandIdentityOutput(BaseModel):
    """Simple brand identity output"""
    id: UUID = Field(..., description="Brand identity unique identifier")
    name: str = Field(..., description="Brand name")
    industry: str = Field(..., description="Industry category")
    colors: str = Field(..., description="Brand colors")
    tagline: Optional[str] = Field(None, description="Brand tagline")
    created_at: datetime = Field(..., description="Creation timestamp")
    is_complete: bool = Field(..., description="Whether brand is complete")


class MarketResearchOutput(BaseModel):
    """Market research output"""
    brand_name: str = Field(..., description="Brand name")
    category: str = Field(..., description="Industry category")
    sub_category: str = Field(..., description="Sub-category")
    industry_vertical: str = Field(..., description="Industry vertical")
    markets: List[str] = Field(..., description="Target markets")

class BrandGenerationResponse(BaseModel):
    """Response from brand generation service"""
    success: bool = Field(..., description="Whether generation was successful")
    brand_identity: Optional[BrandIdentityOutput] = Field(None, description="Generated brand identity")
    market_research: Optional[MarketResearchData] = Field(None, description="Market research data")
    message: str = Field(..., description="Human-readable result message")
