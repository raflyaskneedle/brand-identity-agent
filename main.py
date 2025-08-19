from fastapi import FastAPI
from contextlib import asynccontextmanager

from routes.brand_routes import router as brand_router
from common.config import config
from common.logging import ApplicationLogger
from common.responses import ResponseBuilder


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    ApplicationLogger.setup_logging(
        level=config.log_level,
        format_type=config.log_format,
        log_file=config.log_file
    )
    
    logger = ApplicationLogger.get_logger("startup")
    logger.info(
        f"Starting {config.app_name} v{config.app_version}",
        extra={
            "environment": config.environment,
            "debug": config.debug,
            "host": config.api_host,
            "port": config.api_port
        }
    )
    
    yield
    
    # Shutdown
    logger.info("Shutting down application")


app = FastAPI(
    title=config.app_name,
    version=config.app_version,
    description="AI-powered brand identity generation service with onion architecture",
    lifespan=lifespan
)

# Include the brand routes
app.include_router(brand_router, prefix="/api")


@app.get("/")
async def root():
    """Root endpoint with application information"""
    return ResponseBuilder.success(
        message=f"Welcome to {config.app_name}",
        data={
            "version": config.app_version,
            "environment": config.environment,
            "docs_url": "/docs"
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=config.api_host,
        port=config.api_port,
        reload=config.api_reload,
        log_level=config.log_level.lower()
    )