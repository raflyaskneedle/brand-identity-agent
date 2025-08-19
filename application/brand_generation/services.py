import time
from domain.brand_identity.aggregates import BrandIdentityAggregate
from domain.brand_identity.entities import BrandIdentity
from infrastructure.agents.brand_identity.workflow import BrandResearchWorkflow
from .dtos import GenerateBrandRequest, BrandIdentityOutput, BrandGenerationResponse
from common.exceptions import LLMServiceError
from common.logging import ApplicationLogger


class BrandGenerationService:
    """
    Brand Identity Generation Service
    Uses A2A (Agent-to-Agent) orchestration for comprehensive brand generation from website URLs:
    - Deep Research Agent: Web search and company intelligence gathering
    - Brand Identity Agent: Brand creation from research findings
    """
    
    def __init__(self, model: str = "gpt-4o"):
        # Initialize A2A research workflow
        self.research_workflow = BrandResearchWorkflow(model=model)
        self.model = model
        self.logger = ApplicationLogger.get_logger(__name__)
    
    async def generate_brand_identity(self, request: GenerateBrandRequest) -> BrandGenerationResponse:
        """
        Generate a complete brand identity from website URL using A2A research workflow
        """
        start_time = time.time()
        
        self.logger.info(
            f"Starting A2A brand generation from website",
            extra={
                "operation": "generate_brand_from_website",
                "website_url": request.website_url,
                "workflow": f"BrandResearchWorkflow-A2A-{self.model}",
                "model": self.model
            }
        )
        
        try:
            # Create domain aggregate for tracking
            aggregate = BrandIdentityAggregate(
                workspace_org_id="default-workspace",
                brand_identity=BrandIdentity()
            )
            
            return await self._generate_with_research_workflow(request, aggregate, start_time)
            
        except Exception as e:
            total_duration = int((time.time() - start_time) * 1000)
            self.logger.error(
                f"Unexpected error: {str(e)}",
                extra={
                    "operation": "generate_brand_from_website",
                    "website_url": request.website_url,
                    "duration_ms": total_duration,
                    "error_type": type(e).__name__
                }
            )
            
            raise LLMServiceError(
                provider="PydanticAI-A2A",
                operation="generate_brand_from_website",
                reason=str(e)
            )
    
    async def _generate_with_research_workflow(self, request: GenerateBrandRequest, 
                                             aggregate: BrandIdentityAggregate, 
                                             start_time: float) -> BrandGenerationResponse:
        """Execute A2A research workflow"""
        workflow_name = self.research_workflow.get_workflow_name()
        
        try:
            self.logger.info(
                f"Executing A2A workflow: {workflow_name}",
                extra={
                    "website_url": request.website_url,
                    "workflow_step": "research_and_generate"
                }
            )
            
            # Execute A2A workflow: Website URL → Research → Brand Identity
            workflow_result = await self.research_workflow.execute_workflow(request.website_url)
            
            # Update aggregate with final results
            aggregate.update_research_data(
                company_name=workflow_result.research_data.company_name,
                industry=workflow_result.research_data.industry
            )
            aggregate.complete_generation()
            
            total_duration = int((time.time() - start_time) * 1000)
            
            self.logger.info(
                f"A2A workflow completed successfully: {workflow_result.brand_identity.name}",
                extra={
                    "operation": "generate_brand_from_website",
                    "company_name": workflow_result.research_data.company_name,
                    "industry": workflow_result.research_data.industry,
                    "website_url": request.website_url,
                    "workflow": workflow_name,
                    "duration_ms": total_duration,
                    "is_complete": workflow_result.brand_identity.is_complete,
                    "approach": "a2a_research_workflow"
                }
            )
            
            return BrandGenerationResponse(
                success=True,
                brand_identity=workflow_result.brand_identity,
                message=f"Successfully generated brand identity for {workflow_result.research_data.company_name} using A2A research workflow with {self.model} model"
            )
            
        except Exception as e:
            total_duration = int((time.time() - start_time) * 1000)
            self.logger.error(
                f"A2A workflow failed: {str(e)}",
                extra={
                    "website_url": request.website_url,
                    "workflow": workflow_name,
                    "duration_ms": total_duration,
                    "error_type": type(e).__name__
                }
            )
            raise