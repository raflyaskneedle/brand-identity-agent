"""
Prompts package for AI agents
Contains all system prompts and templates for the multi-agent system
"""

from .market_analyst_prompts import (
    MARKET_ANALYST_SYSTEM_PROMPT,
    PROMPT_GENERATOR_SYSTEM_PROMPT
)
from .brand_identity_prompts import BRAND_IDENTITY_SYSTEM_PROMPT

__all__ = [
    "MARKET_ANALYST_SYSTEM_PROMPT",
    "PROMPT_GENERATOR_SYSTEM_PROMPT",
    "BRAND_IDENTITY_SYSTEM_PROMPT"
]
