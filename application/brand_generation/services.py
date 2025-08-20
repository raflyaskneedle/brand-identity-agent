import time
from domain.brand_identity.aggregates import BrandIdentityAggregate
from domain.brand_identity.entities import BrandIdentity
from infrastructure.agents import MarketAnalystAgent, BrandIdentityAgent, MarketResearchData, BrandIdentityData
from .dtos import GenerateBrandRequest, BrandIdentityOutput, BrandGenerationResponse
from common.exceptions import LLMServiceError
from common.logging import ApplicationLogger


class BrandGenerationService:

    def __init__(self):
        # Initialize specialized agents
        self.market_analyst = MarketAnalystAgent()
        self.brand_identity_agent = BrandIdentityAgent()
        self.logger = ApplicationLogger.get_logger(__name__)

    async def generate_brand_identity(self, request: GenerateBrandRequest) -> BrandGenerationResponse:
        start_time = time.time()
        self.logger.info(f"Starting brand generation from website: {request.website_url}")

        try:
            # Create domain aggregate
            aggregate = BrandIdentityAggregate(
                workspace_org_id="default-workspace",
                brand_identity=BrandIdentity()
            )

            # Step 1: Analyze market
            market_research = await self.market_analyst.analyze_market_from_website(request.website_url)
            print("market_research: ", market_research)

            # Step 2: Create brand identity
            brand_identity = await self.brand_identity_agent.create_brand_identity(market_research.dict())

            # Update aggregate with results
            aggregate.update_research_data(
                company_name=market_research.brand_name,
                industry=market_research.category
            )
            aggregate.set_colors(brand_identity.colors)
            aggregate.set_tagline(brand_identity.tagline)
            aggregate.complete_generation()

            # Create response
            brand_output = BrandIdentityOutput(
                id=aggregate.brand_identity.id,
                name=brand_identity.name,
                industry=brand_identity.industry,
                colors=brand_identity.colors,
                tagline=brand_identity.tagline,
                created_at=aggregate.brand_identity.created_at,
                is_complete=True
            )

            self.logger.info(f"Brand generation completed: {brand_identity.name}")

            return BrandGenerationResponse(
                success=True,
                brand_identity=brand_output,
                market_research=market_research,
                message=f"Successfully generated brand identity for {market_research.brand_name}"
            )

        except Exception as e:
            self.logger.error(f"Brand generation failed: {str(e)}")
            raise LLMServiceError(
                provider="OpenAI-TwoAgent",
                operation="generate_brand_from_website",
                reason=str(e)
            )
