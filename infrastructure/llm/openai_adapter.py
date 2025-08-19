from typing import Optional
from .base_llm import BaseLLMAdapter


class OpenAIAdapter(BaseLLMAdapter):
    """Simple OpenAI adapter for brand identity generation"""
    
    def __init__(self, api_key: str = "demo-key"):
        self.api_key = api_key
        self.model = "gpt-4"
    
    async def generate_text(self, prompt: str) -> str:
        """Generate text response - simplified for demo"""
        # For demo purposes, return mock responses
        return "Demo response from OpenAI"
    
    async def generate_colors(self, industry: str) -> str:
        """Generate colors based on industry"""
        # Simple mock implementation
        color_map = {
            "tech": "blue, white, gray",
            "food": "red, yellow, green",
            "healthcare": "blue, white, green",
            "finance": "blue, gold, white"
        }
        return color_map.get(industry.lower(), "blue, white")
    
    async def generate_tagline(self, company_name: str, industry: str) -> str:
        """Generate tagline"""
        # Simple mock for now
        return f"Your trusted {industry} partner"
    
    def get_service_name(self) -> str:
        """Get service name"""
        return f"OpenAI {self.model}"
    
    async def health_check(self) -> bool:
        """Check if service is available"""
        return True  # Always return true for demo