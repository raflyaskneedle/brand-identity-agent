from fastapi import APIRouter
from application.brand_generation.services import BrandGenerationService
from application.brand_generation.dtos import GenerateBrandRequest, BrandGenerationResponse
from common.route_handlers import handle_exceptions
from common.responses import ResponseBuilder, SuccessResponse
from common.logging import ApplicationLogger

# Create router with prefix and tags for grouping
router = APIRouter(
    prefix="/brand-identities",
    tags=["Brand Identity Generation"],
    responses={404: {"description": "Not found"}}
)

logger = ApplicationLogger.get_logger(__name__)


@router.post("/generate", response_model=SuccessResponse[BrandGenerationResponse])
@handle_exceptions
async def generate_brand_identity(request: GenerateBrandRequest):
    """
    Generate brand identity from company website URL using A2A research workflow
    
    This endpoint uses Agent-to-Agent orchestration:
    1. Deep Research Agent searches the web for company information
    2. Brand Identity Agent creates a brand based on research findings
    """
    logger.info(f"A2A brand generation request for website: {request.website_url}")
    
    service = BrandGenerationService()
    result = await service.generate_brand_identity(request)
    
    logger.info("A2A brand identity generated from website research")
    return ResponseBuilder.success(
        data=result,
        message="Brand identity generated successfully from website research"
    )



