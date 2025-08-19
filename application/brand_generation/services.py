import time
from domain.brand_identity.entities import BrandIdentity
from domain.brand_identity.aggregates import BrandIdentityAggregate
from infrastructure.llm.base_llm import BaseLLMAdapter
from infrastructure.llm.openai_adapter import OpenAIAdapter
from .dtos import GenerateBrandRequest, BrandIdentityOutput, BrandGenerationResponse
from common.exceptions import BusinessRuleError, LLMServiceError
from common.logging import ApplicationLogger


class BrandGenerationService:
    """AI-powered brand generation service"""
    
    def __init__(self, llm_adapter: BaseLLMAdapter = None):
        self.llm = llm_adapter or OpenAIAdapter()
        self.logger = ApplicationLogger.get_logger(__name__)
    
    async def generate_brand_identity(self, request: GenerateBrandRequest) -> BrandGenerationResponse:
        """Generate a complete brand identity using AI"""
        start_time = time.time()
        
        self.logger.info(
            f"Starting brand generation for {request.company_name} in {request.industry} industry"
        )
        
        try:
            # Create aggregate to manage business rules
            aggregate = BrandIdentityAggregate(workspace_org_id="default")
            
            # Initialize brand
            self.logger.debug("Initializing brand identity")
            aggregate.initialize_brand(request.company_name, request.industry)
            
            # Generate colors using AI
            self.logger.debug("Generating colors with AI")
            colors_start = time.time()
            colors = await self.llm.generate_colors(request.industry)
            colors_duration = (time.time() - colors_start) * 1000
            
            ApplicationLogger.log_service_call(
                self.logger, "LLM", "generate_colors", colors_duration, True,
                {"industry": request.industry, "result": colors}
            )
            
            aggregate.set_colors(colors)
            
            # Generate tagline using AI
            self.logger.debug("Generating tagline with AI")
            tagline_start = time.time()
            tagline = await self.llm.generate_tagline(request.company_name, request.industry)
            tagline_duration = (time.time() - tagline_start) * 1000
            
            ApplicationLogger.log_service_call(
                self.logger, "LLM", "generate_tagline", tagline_duration, True,
                {"company": request.company_name, "industry": request.industry, "result": tagline}
            )
            
            aggregate.set_tagline(tagline)
            
            # Convert to output DTO
            brand_output = BrandIdentityOutput(
                id=aggregate.brand_identity.id,
                name=aggregate.brand_identity.name,
                industry=aggregate.brand_identity.industry,
                colors=aggregate.brand_identity.colors,
                tagline=aggregate.brand_identity.tagline,
                created_at=aggregate.brand_identity.created_at,
                is_complete=aggregate.is_complete()
            )
            
            total_duration = (time.time() - start_time) * 1000
            self.logger.info(
                f"Successfully generated brand identity for {request.company_name}",
                extra={
                    "brand_id": str(brand_output.id),
                    "duration_ms": total_duration,
                    "is_complete": brand_output.is_complete
                }
            )
            
            return BrandGenerationResponse(
                success=True,
                brand_identity=brand_output,
                message=f"Successfully generated brand identity for {request.company_name}"
            )
            
        except ValueError as e:
            # Business rule violations
            self.logger.warning(f"Business rule violation: {str(e)}")
            raise BusinessRuleError(
                rule=str(e),
                context={
                    "company_name": request.company_name,
                    "industry": request.industry
                }
            )
        except Exception as e:
            # LLM or other service errors
            self.logger.error(f"Error during brand generation: {str(e)}")
            ApplicationLogger.log_exception(self.logger, e, {
                "operation": "generate_brand_identity",
                "company_name": request.company_name,
                "industry": request.industry
            })
            raise LLMServiceError(
                service_name="OpenAI",
                reason=str(e),
                cause=e
            )