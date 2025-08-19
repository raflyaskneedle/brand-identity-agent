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
    logger.info(f"Brand identity generation request for {request.company_name} in {request.industry}")
    
    # Use default hybrid agent (DSPy + Pydantic AI)
    service = BrandGenerationService()
    result = await service.generate_brand_identity(request)
    
    logger.info(f"Brand identity generated for {request.company_name}")
    
    return ResponseBuilder.success(
        data=result,
        message=f"Brand identity generated successfully for {request.company_name}"
    )
