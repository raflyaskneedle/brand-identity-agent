"""
Agent Manager - Infrastructure Layer
Manages different types of AI agents and provides a unified interface
"""
from typing import Optional, Dict, Any
from enum import Enum

from .base_agent import BaseAgent
from ..brand_identity.brand_identity_agent import BrandIdentityAgent, BrandRequest
from application.brand_generation.dtos import BrandIdentityOutput
from common.logging import ApplicationLogger


class AgentType(Enum):
    """Available agent types"""
    BRAND_IDENTITY = "brand_identity"  # Hybrid Pydantic AI + DSPy (default)
    # Future: Add other specialized agents as needed


class AgentManager:
    """
    Manages different AI agents and provides a unified interface
    Allows switching between different AI frameworks seamlessly
    """
    
    def __init__(self, default_agent_type: AgentType = AgentType.BRAND_IDENTITY):
        self.default_agent_type = default_agent_type
        self.logger = ApplicationLogger.get_logger(__name__)
        self._agents: Dict[AgentType, BaseAgent] = {}
        
        # Initialize default agent
        self._initialize_agent(default_agent_type)
    
    def _initialize_agent(self, agent_type: AgentType) -> BaseAgent:
        """Initialize a specific agent type"""
        if agent_type in self._agents:
            return self._agents[agent_type]
        
        try:
            if agent_type == AgentType.BRAND_IDENTITY:
                agent = BrandIdentityAgent()
            else:
                raise ValueError(f"Unsupported agent type: {agent_type}")
            
            self._agents[agent_type] = agent
            self.logger.info(f"Initialized agent: {agent.get_agent_name()}")
            return agent
            
        except Exception as e:
            self.logger.error(f"Failed to initialize agent {agent_type}: {e}")
            raise
    
    def get_agent(self, agent_type: Optional[AgentType] = None) -> BaseAgent:
        """
        Get an agent instance
        
        Args:
            agent_type: Type of agent to get. If None, uses default.
            
        Returns:
            BaseAgent instance
        """
        agent_type = agent_type or self.default_agent_type
        
        if agent_type not in self._agents:
            return self._initialize_agent(agent_type)
        
        return self._agents[agent_type]
    
    async def generate_brand_identity(
        self, 
        request: BrandRequest,
        agent_type: Optional[AgentType] = None
    ) -> BrandIdentityOutput:
        """
        Generate brand identity using specified agent
        
        Args:
            request: Brand generation request
            agent_type: Type of agent to use. If None, uses default.
            
        Returns:
            Generated brand identity
        """
        agent = self.get_agent(agent_type)
        
        # Check if agent has specialized brand identity method
        if hasattr(agent, 'generate_brand_identity'):
            return await agent.generate_brand_identity(request)
        else:
            # Fallback to structured output method
            prompt = f"""
            Company Name: {request.company_name}
            Industry: {request.industry}
            Additional Context: {request.additional_context or 'None provided'}
            
            Create a complete brand identity.
            """
            return await agent.generate_structured_output(prompt, BrandIdentityOutput)
    

    async def generate_text(
        self, 
        prompt: str,
        agent_type: Optional[AgentType] = None,
        **kwargs
    ) -> str:
        """Generate text using specified agent"""
        agent = self.get_agent(agent_type)
        return await agent.generate_text(prompt, **kwargs)
    
    async def generate_structured_output(
        self,
        prompt: str,
        output_type: type,
        agent_type: Optional[AgentType] = None,
        **kwargs
    ) -> Any:
        """Generate structured output using specified agent"""
        agent = self.get_agent(agent_type)
        return await agent.generate_structured_output(prompt, output_type, **kwargs)
    

    
    def get_agent_info(self, agent_type: Optional[AgentType] = None) -> Dict[str, Any]:
        """Get information about an agent"""
        agent = self.get_agent(agent_type)
        return {
            "name": agent.get_agent_name(),
            "type": (agent_type or self.default_agent_type).value,
            "specialized_methods": [
                method for method in dir(agent) 
                if method.startswith('generate_') and not method.startswith('_')
            ]
        }