"""
Brand Research Workflow - A2A Implementation
Agent-to-Agent orchestration for complete brand identity generation from website URL
"""
from pydantic import BaseModel
from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIResponsesModel, OpenAIResponsesModelSettings
from openai.types.responses import WebSearchToolParam

from .deep_research_agent import DeepResearchAgent, WebsiteResearchRequest
from .brand_identity_agent import BrandIdentityAgent, BrandRequest
from application.brand_generation.dtos import ResearchOutput, BrandIdentityOutput
from common.logging import ApplicationLogger
from common.config import config

# Only using OpenAI for A2A workflow - no fallback needed


class WorkflowInput(BaseModel):
    """Input for the complete brand research workflow"""
    website_url: str


class WorkflowOutput(BaseModel):
    """Output from the complete brand research workflow"""
    research_data: ResearchOutput
    brand_identity: BrandIdentityOutput


class BrandResearchWorkflow:
    """
    A2A Brand Research Workflow
    
    Orchestrates the complete process:
    1. Website URL → Deep Research Agent → Company Research Data
    2. Research Data → Brand Identity Agent → Brand Identity
    
    Uses Pydantic AI's Agent-to-Agent (A2A) capabilities for seamless orchestration.
    """
    
    def __init__(self, model: str = "gpt-4o", anthropic_model: str = "claude-3-5-sonnet-latest"):
        self.model_name = model
        self.anthropic_model_name = anthropic_model
        self.openai_api_key = config.openai_api_key
        self.anthropic_api_key = config.anthropic_api_key
        self.logger = ApplicationLogger.get_logger(__name__)
        
        # Initialize component agents
        self.research_agent = DeepResearchAgent(model, anthropic_model)
        self.brand_agent = BrandIdentityAgent(model, anthropic_model)
        
        # Initialize A2A orchestrator
        self._setup_a2a_orchestrator()
    
    def _setup_a2a_orchestrator(self):
        """Setup the A2A orchestrator agent"""
        try:
            # Use OpenAI Responses API for A2A orchestration with built-in web search
            model_settings = OpenAIResponsesModelSettings(
                openai_builtin_tools=[WebSearchToolParam(type='web_search_preview')],
            )
            model = OpenAIResponsesModel(self.model_name)
            self.logger.info(f"A2A orchestrator initialized with OpenAI Responses API web search: {self.model_name}")
            
            # A2A Orchestrator Agent with built-in web search capabilities
            self.orchestrator = Agent(
                model=model,
                model_settings=model_settings,
                output_type=WorkflowOutput,
                system_prompt="""You are an AI workflow orchestrator specialized in brand research and identity generation.

Your role is to coordinate between two specialized agents:
1. Deep Research Agent - Analyzes company websites and gathers business intelligence
2. Brand Identity Agent - Creates comprehensive brand identities based on research

Process:
1. Take a website URL as input
2. Coordinate with the research agent to gather comprehensive company information
3. Pass the research data to the brand identity agent for brand generation
4. Ensure the final output includes both research findings and brand identity

Maintain consistency between research insights and brand recommendations.
Ensure all brand elements align with the company's actual business model and values."""
            )
            
            self.logger.info("A2A orchestrator agent initialized successfully")
            
        except Exception as e:
            self.logger.error(f"A2A orchestrator initialization failed: {e}")
            raise
    
    async def execute_workflow(self, website_url: str) -> WorkflowOutput:
        """
        Execute the complete brand research workflow
        
        Args:
            website_url: Company website URL to research and generate brand for
            
        Returns:
            WorkflowOutput: Complete workflow result with research and brand identity
        """
        try:
            self.logger.info(f"Starting A2A brand research workflow for: {website_url}")
            
            # Step 1: Research the company
            self.logger.info("Step 1: Executing deep research...")
            research_request = WebsiteResearchRequest(website_url=website_url)
            research_data = await self.research_agent.research_company(research_request)
            
            self.logger.info(f"Research completed for: {research_data.company_name}")
            
            # Step 2: Generate brand identity from research
            self.logger.info("Step 2: Generating brand identity...")
            brand_request = BrandRequest(
                company_name=research_data.company_name,
                industry=research_data.industry,
                additional_context=f"""
                Company Research Data:
                - Description: {research_data.company_description}
                - Target Audience: {research_data.target_audience or 'Not specified'}
                - Key Values: {', '.join(research_data.key_values) if research_data.key_values else 'Not specified'}
                - Products/Services: {', '.join(research_data.products_services) if research_data.products_services else 'Not specified'}
                - Competitive Advantages: {', '.join(research_data.competitive_advantages) if research_data.competitive_advantages else 'Not specified'}
                - Website Tone: {research_data.website_tone or 'Not specified'}
                
                Please create a brand identity that reflects these research findings and aligns with the company's actual business model and values.
                """
            )
            
            brand_identity = await self.brand_agent.generate_brand_identity(brand_request)
            
            self.logger.info(f"Brand identity generated successfully for: {brand_identity.name}")
            
            # Create workflow output
            workflow_result = WorkflowOutput(
                research_data=research_data,
                brand_identity=brand_identity
            )
            
            self.logger.info("A2A workflow completed successfully")
            return workflow_result
            
        except Exception as e:
            self.logger.error(f"A2A workflow failed: {e}")
            raise
    
    async def execute_with_orchestrator(self, website_url: str) -> WorkflowOutput:
        """
        Execute workflow using A2A orchestrator (alternative approach)
        
        This method demonstrates using a single orchestrator agent to coordinate
        the entire workflow, rather than manually calling each agent.
        """
        try:
            self.logger.info(f"Starting A2A orchestrated workflow for: {website_url}")
            
            orchestrator_prompt = f"""
            Execute a complete brand research and identity generation workflow for the website: {website_url}
            
            Process:
            1. Research the company thoroughly using web search and content analysis
            2. Extract comprehensive business information including:
               - Company name, industry, and description
               - Target audience and market positioning  
               - Key values, products/services, and competitive advantages
               - Brand tone and communication style
            3. Generate a complete brand identity based on the research including:
               - Professional brand colors that reflect the industry and company values
               - A memorable tagline that captures the brand essence
               - Consistent brand elements aligned with the research findings
            
            Provide both the research data and the generated brand identity.
            """
            
            result = await self.orchestrator.run(orchestrator_prompt)
            
            self.logger.info("A2A orchestrated workflow completed successfully")
            return result.output
            
        except Exception as e:
            self.logger.error(f"A2A orchestrated workflow failed: {e}")
            raise
    
    def get_workflow_name(self) -> str:
        """Get the workflow name/identifier"""
        return f"BrandResearchWorkflow-A2A-{self.model_name}"