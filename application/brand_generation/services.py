import time
from domain.brand_identity.aggregates import BrandIdentityAggregate
from domain.market_research.aggregates import MarketResearchAggregate
from domain.market_research.entities import MarketResearch
from infrastructure.agents import MarketAnalystAgent, BrandIdentityAgent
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
                workspace_org_id="default-workspace"
            )

            # Step 1: Analyze market
            market_research = await self.market_analyst.analyze_market_from_website(request.website_url)
            print("✅ 🔗 market_research: ", market_research)

            market_research_aggregate = MarketResearchAggregate(
                workspace_org_id="default-workspace",
                market_research=MarketResearch(
                    brand_name=market_research.brand_name,
                    website_url=market_research.website_url,
                    deep_research_output=market_research.deep_research_output,
                    category=market_research.category,
                    sub_category=market_research.sub_category,
                    industry_vertical=market_research.industry_vertical,
                    markets=market_research.markets
                )
            )

            print("✅ 🔗 market_research_aggregate: ", market_research_aggregate.to_dict())

            # Step 2: Create brand identity
            brand_identity = await self.brand_identity_agent.create_brand_identity(market_research.deep_research_output)
            print("✅ 🔗 brand_identity: ", brand_identity)

            # Create response
            brand_output = BrandIdentityOutput(
                id=aggregate.brand_identity.id,
                name=brand_identity.name,
                is_complete=True
            )

            self.logger.info(f"Brand identity generation completed: {brand_identity.name}")

            # Convert DeepResearchData to MarketResearchData for response
            from infrastructure.agents.market_analyst_agent import MarketResearchData
            market_research_data = MarketResearchData(
                brand_name=market_research.brand_name,
                category=market_research.category,
                sub_category=market_research.sub_category,
                industry_vertical=market_research.industry_vertical,
                markets=market_research.markets
            )

            return BrandGenerationResponse(
                success=True,
                brand_identity=brand_output,
                market_research=market_research_data,
                message=f"Successfully generated brand identity for {market_research.brand_name}"
            )

        except Exception as e:
            self.logger.error(f"Brand identity generation failed: {str(e)}")
            raise LLMServiceError(
                provider="LLM-Service",
                operation="generate_brand_identity",
                reason=str(e)
            )
