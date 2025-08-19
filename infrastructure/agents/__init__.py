"""
AI Agents Infrastructure
Specialized agent system for different domains

Structure:
- core/: Base classes for consistent agent interface
- brand_identity/: Brand identity specialized agents  
- utils/: Shared utilities (future)
- Future: logo_design/, website_content/, social_media/, etc.

Each service directly uses its specialized agent for simplicity and clarity.
"""
from .core import BaseAgent
from .brand_identity import BrandIdentityAgent, BrandRequest

__all__ = [
    "BaseAgent",
    "BrandIdentityAgent", 
    "BrandRequest"
]
