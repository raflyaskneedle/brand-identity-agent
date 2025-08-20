"""
Brand Identity Agent
Generates comprehensive brand identity from market research data
"""
from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIModel
from pydantic import BaseModel, Field
import logfire
from common.config import config
from common.logging import ApplicationLogger
from .utils.logfire_config import log_agent_execution
from pydantic_ai.providers.openai import OpenAIProvider

class BrandIdentityData(BaseModel):
    """Brand identity output structure"""
    name: str
    industry: str
    colors: str
    tagline: str
    brand_personality: str
    visual_style: str
    tone_of_voice: str
    brand_values: list[str]


class BrandIdentityAgent:
    """
    Brand Identity Agent for comprehensive brand creation
    Creates brand identity based on market research insights using Pydantic AI
    """

    def __init__(self, model: str = "openai:gpt-4o"):
        self.model = model
        self.logger = ApplicationLogger.get_logger(__name__)

        # Initialize OpenAI model
        openai_model = OpenAIModel(
            model_name="gpt-4o",
            provider=OpenAIProvider(api_key=config.openai_api_key)
        )

        # Create Pydantic AI agent
        self.agent = Agent(
            model=openai_model,
            output_type=BrandIdentityData,
            system_prompt=self._get_system_prompt()
        )

    async def create_brand_identity(self, market_data) -> BrandIdentityData:
        """
        Create comprehensive brand identity from market research data
        """
        brand_name = getattr(market_data, 'brand_name', 'Unknown')

        with logfire.span("brand_identity.create", brand_name=brand_name) as span:
            self.logger.info(f"Starting brand identity creation for: {brand_name}")
            log_agent_execution("BrandIdentity", "create_brand_identity", brand_name=brand_name)

            try:
                # Create brand identity prompt with market research data
                prompt = self._create_brand_identity_prompt(market_data)

                # Use Pydantic AI agent to generate structured brand identity
                result = await self.agent.run(prompt)
                brand_identity = result.output

                self.logger.info(f"Brand identity created for: {brand_identity.name}")
                span.set_attribute("brand.name", brand_identity.name)
                span.set_attribute("brand.industry", brand_identity.industry)
                return brand_identity

            except Exception as e:
                self.logger.error(f"Brand identity creation failed: {str(e)}")
                span.record_exception(e)
                raise

    def _get_system_prompt(self) -> str:
        """Get the system prompt for the brand identity agent"""
        return """
        You are a Senior Brand Strategist with expertise in creating comprehensive brand identities.

        Your role is to analyze market research data and create authentic, differentiated brand identities
        that resonate with target audiences and reflect the company's market position.

        Focus on creating brand elements that:
        - Differentiate from competitors in the market
        - Authentically reflect the business model and industry
        - Resonate emotionally with the target audience
        - Are implementable across all brand touchpoints
        - Create a cohesive and memorable brand experience

        Return your analysis in the exact JSON format specified by the BrandIdentityData model.
        """

    def _create_brand_identity_prompt(self, market_data) -> str:
        """Create comprehensive brand identity prompt based on market research"""
        brand_name = getattr(market_data, 'brand_name', 'N/A')
        category = getattr(market_data, 'category', 'N/A')
        sub_category = getattr(market_data, 'sub_category', 'N/A')
        industry_vertical = getattr(market_data, 'industry_vertical', 'N/A')
        markets = getattr(market_data, 'markets', [])

        return f"""
        Create a comprehensive brand identity based on the following market research:

        Brand Name: {brand_name}
        Category: {category}
        Sub-Category: {sub_category}
        Industry Vertical: {industry_vertical}
        Target Markets: {', '.join(markets)}

        Generate a complete brand identity including:
        1. Brand name (use the detected company name: {brand_name})
        2. Industry classification
        3. Brand colors (3-5 specific colors with hex codes that reflect brand personality)
        4. Compelling tagline that captures the brand essence
        5. Brand personality (3-5 adjectives that describe the brand character)
        6. Visual style direction (modern, classic, minimalist, bold, etc.)
        7. Tone of voice (professional, friendly, authoritative, conversational, etc.)
        8. Core brand values (3-5 key values that guide the brand)

        Ensure the brand identity is authentic, differentiated, and market-appropriate.
        """
