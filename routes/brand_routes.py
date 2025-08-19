from fastapi import APIRouter
from application.brand_generation.services import BrandGenerationService
from application.brand_generation.dtos import GenerateBrandRequest, BrandIdentityOutput
from common.route_handlers import handle_exceptions
from common.responses import ResponseBuilder, SuccessResponse
from common.logging import ApplicationLogger

# Create router with prefix and tags for grouping
router = APIRouter(
    prefix="/brand-identities",
    tags=["Brand Identities"],
    responses={404: {"description": "Not found"}}
)

logger = ApplicationLogger.get_logger(__name__)
service = BrandGenerationService()


@router.post("/generate", response_model=SuccessResponse[BrandIdentityOutput])
@handle_exceptions
async def generate_brand_identity(request: GenerateBrandRequest):
    """Generate a new brand identity using AI"""
    logger.info(f"Generating brand identity for: {request.company_name}")
    service_response = await service.generate_brand_identity(request)
    logger.info(f"Successfully generated brand identity: {service_response.brand_identity.id}")
    
    return ResponseBuilder.success(
        message=f"Successfully generated brand identity for {request.company_name}",
        data=service_response.brand_identity
    )


