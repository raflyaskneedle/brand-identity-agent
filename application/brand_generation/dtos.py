from pydantic import BaseModel, Field
from typing import Optional
from uuid import UUID
from datetime import datetime


class GenerateBrandRequest(BaseModel):
    """Request to generate a new brand identity"""
    company_name: str = Field(..., min_length=1, description="Name of the company/brand")
    industry: str = Field(..., description="Industry category (e.g., tech, food, healthcare)")
    additional_context: Optional[str] = Field(None, description="Additional context for AI generation")


class BrandIdentityOutput(BaseModel):
    """Simple brand identity output"""
    id: UUID = Field(..., description="Brand identity unique identifier")
    name: str = Field(..., description="Brand name")
    industry: str = Field(..., description="Industry category")
    colors: str = Field(..., description="Brand colors")
    tagline: Optional[str] = Field(None, description="Brand tagline")
    created_at: datetime = Field(..., description="Creation timestamp")
    is_complete: bool = Field(..., description="Whether brand is complete")


class BrandGenerationResponse(BaseModel):
    """Response from brand generation service"""
    success: bool = Field(..., description="Whether generation was successful")
    brand_identity: Optional[BrandIdentityOutput] = Field(None, description="Generated brand identity")
    message: str = Field(..., description="Human-readable result message")