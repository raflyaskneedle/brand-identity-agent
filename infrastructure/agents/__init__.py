"""
AI Agents Infrastructure
Specialized agent system for different domains

Structure:
- core/: Base classes for consistent agent interface
- market_analyst_agent: Market research and company intelligence
- brand_identity_agent: Brand identity creation from market research
- utils/: Shared utilities (future)
- Future: logo_design/, website_content/, social_media/, etc.

Each service directly uses its specialized agent for simplicity and clarity.
"""
from .base_agent import BaseAgent
from .market_analyst_agent import MarketAnalystAgent, MarketResearchData
from .brand_identity_agent import BrandIdentityAgent, BrandIdentityData

__all__ = [
    "BaseAgent",
    "MarketAnalystAgent",
    "MarketResearchData",
    "BrandIdentityAgent", 
    "BrandIdentityData"
]
