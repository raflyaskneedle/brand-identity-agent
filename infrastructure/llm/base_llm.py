from abc import ABC, abstractmethod


class BaseLLMAdapter(ABC):
    """Simple base class for LLM adapters"""
    
    @abstractmethod
    async def generate_text(self, prompt: str) -> str:
        """Generate text response"""
        pass
    
    @abstractmethod
    async def generate_colors(self, industry: str) -> str:
        """Generate colors for industry"""
        pass
    
    @abstractmethod
    async def generate_tagline(self, company_name: str, industry: str) -> str:
        """Generate tagline"""
        pass
    
    @abstractmethod
    def get_service_name(self) -> str:
        """Get service name"""
        pass
    
    @abstractmethod
    async def health_check(self) -> bool:
        """Check if service is available"""
        pass