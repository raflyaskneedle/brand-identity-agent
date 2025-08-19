"""
Deep Research AI Agent - Infrastructure Layer
Specialized agent for researching companies from website URLs
Uses web search and content analysis to extract company information
"""
import dspy
from pydantic import BaseModel
from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIResponsesModel, OpenAIResponsesModelSettings
from openai.types.responses import WebSearchToolParam

from ..core.base_agent import BaseAgent
from application.brand_generation.dtos import ResearchOutput
from common.logging import ApplicationLogger
from common.config import config

# Only using OpenAI for deep research - no fallback needed


class WebsiteResearchRequest(BaseModel):
    """Input model for website research"""
    website_url: str
    

class CompanyResearchSignature(dspy.Signature):
    """Extract company information from website content"""
    website_url: str = dspy.InputField(desc="Company website URL")
    website_content: str = dspy.InputField(desc="Website content to analyze")
    
    company_name: str = dspy.OutputField(desc="Extracted company name")
    industry: str = dspy.OutputField(desc="Detected industry category")
    description: str = dspy.OutputField(desc="Company description summary")


class DeepResearchAgent(BaseAgent):
    """
    Deep Research AI Agent
    
    Specialized for extracting comprehensive company information from website URLs.
    Uses web search capabilities and content analysis to gather business intelligence.
    """
    
    def __init__(self, model: str = "gpt-4o", anthropic_model: str = "claude-3-5-sonnet-latest"):
        # Model configuration
        self.model_name = model
        self.anthropic_model_name = anthropic_model
        self.openai_api_key = config.openai_api_key
        self.anthropic_api_key = config.anthropic_api_key
        self.logger = ApplicationLogger.get_logger(__name__)
        
        # Initialize both DSPy and Pydantic AI
        self._setup_dspy()
        self._setup_pydantic_ai()
    
    def _setup_dspy(self):
        """Setup DSPy for content analysis"""
        try:
            # Primary OpenAI language model
            primary_lm = dspy.LM(
                model=f"openai/{self.model_name}", 
                max_tokens=1500
            )
            
            # Only use OpenAI for DSPy - no fallback needed
            self.primary_lm = primary_lm
            self.fallback_lm = None
            self.logger.info(f"DSPy research model configured: {self.model_name} (OpenAI only)")
            
            # Configure primary model
            dspy.configure(lm=primary_lm)
            
            # Initialize DSPy modules
            self.company_analyzer = dspy.ChainOfThought(CompanyResearchSignature)
            
            self.logger.info("DSPy research modules initialized")
            
        except Exception as e:
            self.logger.warning(f"DSPy initialization failed: {e}")
            # Fallback to basic predictor
            self.company_analyzer = dspy.Predict(CompanyResearchSignature)
    
    def _setup_pydantic_ai(self):
        """Setup Pydantic AI for structured research output with OpenAI Responses API web search"""
        try:
            # Setup OpenAI Responses API with built-in web search
            model_settings = OpenAIResponsesModelSettings(
                openai_builtin_tools=[WebSearchToolParam(type='web_search_preview')],
            )
            model = OpenAIResponsesModel(self.model_name)
            self.logger.info(f"Initialized OpenAI Responses API model with built-in web search: {self.model_name}")
            
            # Research agent with built-in web search capabilities
            self.research_agent = Agent(
                model=model,
                model_settings=model_settings,
                output_type=ResearchOutput,
                system_prompt="""You are a professional business research analyst specializing in company intelligence gathering.

Your expertise includes:
- Website content analysis and information extraction
- Industry classification and market analysis
- Business model and value proposition identification
- Competitive positioning and differentiation analysis

When researching a company:
1. First, search for and analyze the company's website content
2. Extract key business information systematically
3. Identify the company's industry, target market, and positioning
4. Analyze their products/services and unique value propositions
5. Assess their brand tone and communication style

Provide comprehensive, accurate, and structured research output that captures the essence of the company's business and brand positioning."""
            )
            
            self.logger.info("Pydantic AI research agent initialized with web search capabilities")
            
        except Exception as e:
            self.logger.error(f"Pydantic AI research initialization failed: {e}")
            raise

    def _try_dspy_with_fallback(self, generator, **kwargs):
        """Try DSPy generation with fallback to Anthropic model if available"""
        try:
            # Try primary model first
            return generator(**kwargs)
        except Exception as e:
            if self.fallback_lm:
                self.logger.warning(f"Primary DSPy research model failed: {e}, trying fallback")
                try:
                    # Temporarily switch to fallback model
                    original_lm = dspy.settings.lm
                    dspy.configure(lm=self.fallback_lm)
                    result = generator(**kwargs)
                    # Switch back to primary
                    dspy.configure(lm=original_lm)
                    return result
                except Exception as fallback_error:
                    self.logger.error(f"Fallback DSPy research model also failed: {fallback_error}")
                    # Switch back to primary
                    dspy.configure(lm=original_lm)
                    raise
            else:
                raise
    
    async def research_company(self, request: WebsiteResearchRequest) -> ResearchOutput:
        """
        Research a company from their website URL
        
        Args:
            request: Website research request containing the URL
            
        Returns:
            ResearchOutput: Comprehensive company research data
        """
        try:
            self.logger.info(f"Starting deep research for website: {request.website_url}")
            
            # Use Pydantic AI agent with web search to research the company
            research_prompt = f"""
            Research the company at this website: {request.website_url}
            
            Please provide comprehensive research including:
            1. Company name and industry classification
            2. Detailed company description and business model
            3. Target audience and market positioning
            4. Key values, mission, and brand personality
            5. Main products/services offered
            6. Competitive advantages and unique selling points
            7. Overall tone and communication style from their website
            
            Use web search to gather additional context about the company if needed.
            Provide accurate, structured information that can be used for brand identity generation.
            """
            
            result = await self.research_agent.run(research_prompt)
            
            self.logger.info(f"Successfully researched company: {result.output.company_name}")
            return result.output
            
        except Exception as e:
            self.logger.error(f"Error researching company: {e}")
            raise
    
    async def generate_structured_output(self, prompt: str, output_type: type, **kwargs) -> any:
        """Generate structured output using Pydantic AI with OpenAI Responses API web search"""
        try:
            # Setup OpenAI Responses API with built-in web search
            model_settings = OpenAIResponsesModelSettings(
                openai_builtin_tools=[WebSearchToolParam(type='web_search_preview')],
            )
            model = OpenAIResponsesModel(self.model_name)
            
            # Create dynamic agent for the output type with built-in web search
            dynamic_agent = Agent(
                model=model,
                model_settings=model_settings,
                output_type=output_type,
                system_prompt=kwargs.get('system_prompt', "Generate structured research response with web search capabilities.")
            )
            
            result = await dynamic_agent.run(prompt)
            return result.output
            
        except Exception as e:
            self.logger.error(f"Error generating structured research output: {e}")
            raise
    
    async def generate_text(self, prompt: str, **kwargs) -> str:
        """Generate plain text response using OpenAI Responses API with web search"""
        try:
            self.logger.info(f"Generating text response: {prompt[:100]}...")
            
            # Setup OpenAI Responses API with built-in web search
            model_settings = OpenAIResponsesModelSettings(
                openai_builtin_tools=[WebSearchToolParam(type='web_search_preview')],
            )
            model = OpenAIResponsesModel(self.model_name)
            
            # Create text generation agent with built-in web search
            text_agent = Agent(
                model=model,
                model_settings=model_settings,
                system_prompt=kwargs.get('system_prompt', "You are a research assistant with web search capabilities. Provide comprehensive, well-researched responses.")
            )
            
            result = await text_agent.run(prompt)
            return result.output
            
        except Exception as e:
            self.logger.error(f"Error generating text response: {e}")
            raise

    def get_agent_name(self) -> str:
        """Get the agent name/identifier"""
        return f"DeepResearchAgent-{self.model_name}"