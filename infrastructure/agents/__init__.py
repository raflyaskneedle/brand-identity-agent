"""
AI Agents Infrastructure
Organized agent system supporting multiple domains and agent-to-agent communication

Structure:
- core/: Base classes and agent management
- brand_identity/: Brand identity specialized agents
- utils/: Shared utilities and communication protocols
- Future: marketing/, design/, content/, etc.
"""
from .core import BaseAgent, AgentManager, AgentType
from .brand_identity import BrandIdentityAgent, BrandRequest

__all__ = [
    "BaseAgent", 
    "AgentManager", 
    "AgentType",
    "BrandIdentityAgent", 
    "BrandRequest"
]
