"""
Base Agent - Infrastructure Layer
Abstract base for AI agents using different frameworks
"""
from abc import ABC, abstractmethod
from typing import Any


class BaseAgent(ABC):
    """
    Abstract base class for AI agents
    Provides a common interface regardless of the underlying AI framework
    """
    
    @abstractmethod
    async def generate_structured_output(self, prompt: str, output_type: type, **kwargs) -> Any:
        """Generate structured output with validation"""
        raise NotImplementedError
    
    @abstractmethod
    async def generate_text(self, prompt: str, **kwargs) -> str:
        """Generate plain text response"""
        raise NotImplementedError
    
    
    @abstractmethod
    def get_agent_name(self) -> str:
        """Get agent identifier"""
        raise NotImplementedError
    
