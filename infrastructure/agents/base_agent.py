"""
Base Agent - Infrastructure Layer
Abstract base for AI agents using different frameworks
Future-ready for multiple specialized agents
"""
from abc import ABC, abstractmethod
from typing import Any


class BaseAgent(ABC):
    """
    Abstract base class for AI agents
    Provides a common interface for all specialized agents
    
    Future agents: LogoDesignAgent, WebsiteContentAgent, SocialMediaAgent, etc.
    """
    
    @abstractmethod
    async def generate_structured_output(self, prompt: str, output_type: type, **kwargs) -> Any:
        """Generate structured output with validation - Core capability for all agents"""
        raise NotImplementedError
    
    @abstractmethod
    async def generate_text(self, prompt: str, **kwargs) -> str:
        """Generate plain text response - Core capability for all agents"""
        raise NotImplementedError
    
    @abstractmethod
    def get_agent_name(self) -> str:
        """Get agent identifier - Required for logging and debugging"""
        raise NotImplementedError
    
