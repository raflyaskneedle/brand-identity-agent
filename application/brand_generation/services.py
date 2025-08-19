import time
from domain.brand_identity.aggregates import BrandIdentityAggregate
from infrastructure.agents import AgentManager, AgentType, BrandRequest
from .dtos import GenerateBrandRequest, BrandIdentityOutput, BrandGenerationResponse
from common.exceptions import BusinessRuleError, LLMServiceError
from common.logging import ApplicationLogger


class BrandGenerationService:
    """
    Brand Identity Generation Service
    Uses hybrid AI agent (Pydantic AI + DSPy) by default for optimal results
    """
    
    def __init__(self, agent_type: AgentType = AgentType.BRAND_IDENTITY):
        self.agent_manager = AgentManager(agent_type)
        self.agent_type = agent_type
        self.logger = ApplicationLogger.get_logger(__name__)
    
    async def generate_brand_identity(self, request: GenerateBrandRequest) -> BrandGenerationResponse:
        """
        Generate a complete brand identity using specialized brand identity AI agent
        """
        start_time = time.time()
        
        agent_name = self.agent_manager.get_agent_info()["name"]
        self.logger.info(f"Starting brand generation for {request.company_name} in {request.industry} using {agent_name}")
        
        try:
            # Create aggregate to manage business rules
            aggregate = BrandIdentityAggregate(workspace_org_id="default")
            
            # Initialize brand
            self.logger.debug("Initializing brand identity")
            aggregate.initialize_brand(request.company_name, request.industry)
            
            # Convert to agent request format
            agent_request = BrandRequest(
                company_name=request.company_name,
                industry=request.industry,
                additional_context=getattr(request, 'additional_context', None)
            )
            
            # Use specialized brand identity agent
            return await self._generate_with_brand_agent(agent_request, aggregate, start_time)
                
        except ValueError as e:
            # Business rule violations
            self.logger.warning(f"Business rule violation: {str(e)}")
            raise BusinessRuleError(
                rule=str(e),
                context={
                    "company_name": request.company_name,
                    "industry": request.industry
                }
            ) from e
        except Exception as e:
            # LLM or other service errors
            self.logger.error(f"Error during brand generation: {str(e)}")
            ApplicationLogger.log_exception(self.logger, e, {
                "operation": "generate_brand_identity",
                "company_name": request.company_name,
                "industry": request.industry
            })
            raise LLMServiceError(
                provider="PydanticAI",
                operation="generate_brand_identity",
                reason=str(e)
            ) from e
    
    async def _generate_with_brand_agent(self, request: BrandRequest, aggregate: BrandIdentityAggregate, start_time: float) -> BrandGenerationResponse:
        """Generate using specialized brand identity agent"""
        self.logger.info("Using specialized brand identity agent")
        
        # Generate complete brand identity with specialized agent
        brand_start = time.time()
        brand_result = await self.agent_manager.generate_brand_identity(request)
        brand_duration = (time.time() - brand_start) * 1000
        
        ApplicationLogger.log_service_call(
            self.logger, "BrandIdentityAgent", "generate_brand_identity", brand_duration, True,
            {"company": request.company_name, "industry": request.industry, "agent_type": self.agent_type.value}
        )
        
        # Set the generated data on the aggregate
        aggregate.set_colors(brand_result.colors)
        aggregate.set_tagline(brand_result.tagline)
        
        # Create final output DTO using the structured result
        brand_output = BrandIdentityOutput(
            id=aggregate.brand_identity.id,
            name=aggregate.brand_identity.name,
            industry=aggregate.brand_identity.industry,
            colors=brand_result.colors,  # Already validated!
            tagline=brand_result.tagline,  # Already validated!
            created_at=aggregate.brand_identity.created_at,
            is_complete=aggregate.is_complete()
        )
        
        total_duration = (time.time() - start_time) * 1000
        self.logger.info(
            f"Successfully generated brand identity for {request.company_name} using structured outputs",
            extra={
                "brand_id": str(brand_output.id),
                "duration_ms": total_duration,
                "is_complete": brand_output.is_complete,
                "approach": "structured"
            }
        )
        
        return BrandGenerationResponse(
            success=True,
            brand_identity=brand_output,
            message=f"Successfully generated brand identity for {request.company_name} using {self.agent_type.value} agent"
        )