"""
Shared route handlers and decorators for consistent API error handling
"""

import time
from functools import wraps
from typing import Callable, Any, Dict, Optional
from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse

from .exceptions import (
    BaseApplicationError, ValidationError, BusinessRuleError, 
    ServiceError, ExternalAPIError, LLMServiceError, NotFoundError, ErrorCode
)
from .logging import ApplicationLogger


logger = ApplicationLogger.get_logger(__name__)


def handle_exceptions(func: Callable) -> Callable:
    """
    Decorator to handle exceptions consistently across all route handlers
    Converts application exceptions to appropriate HTTP responses
    """
    @wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = time.time()
        
        try:
            # Execute the route handler
            result = await func(*args, **kwargs)
            
            # Log successful request
            duration_ms = (time.time() - start_time) * 1000
            logger.info(
                f"Route {func.__name__} completed successfully",
                extra={
                    "route_handler": func.__name__,
                    "duration_ms": duration_ms,
                    "success": True
                }
            )
            
            return result
            
        except ValidationError as e:
            ApplicationLogger.log_exception(logger, e, {"route_handler": func.__name__})
            raise HTTPException(
                status_code=400,
                detail={
                    "message": e.message,
                    "error_code": e.error_code.value,
                    "field": e.field,
                    "reason": e.reason
                }
            )
            
        except NotFoundError as e:
            ApplicationLogger.log_exception(logger, e, {"route_handler": func.__name__})
            raise HTTPException(
                status_code=404,
                detail={
                    "message": e.message,
                    "error_code": e.error_code.value,
                    "resource_type": e.resource_type,
                    "identifier": e.identifier
                }
            )
            
        except BusinessRuleError as e:
            ApplicationLogger.log_exception(logger, e, {"route_handler": func.__name__})
            raise HTTPException(
                status_code=422,
                detail={
                    "message": e.message,
                    "error_code": e.error_code.value,
                    "rule": e.rule
                }
            )
            
        except LLMServiceError as e:
            ApplicationLogger.log_exception(logger, e, {"route_handler": func.__name__})
            raise HTTPException(
                status_code=503,
                detail={
                    "message": "AI service temporarily unavailable",
                    "error_code": e.error_code.value,
                    "service": e.service_name
                }
            )
            
        except ExternalAPIError as e:
            ApplicationLogger.log_exception(logger, e, {"route_handler": func.__name__})
            raise HTTPException(
                status_code=502,
                detail={
                    "message": "External service error",
                    "error_code": e.error_code.value,
                    "service": e.service_name
                }
            )
            
        except ServiceError as e:
            ApplicationLogger.log_exception(logger, e, {"route_handler": func.__name__})
            raise HTTPException(
                status_code=503,
                detail={
                    "message": e.message,
                    "error_code": e.error_code.value,
                    "service": e.service_name
                }
            )
            
        except BaseApplicationError as e:
            ApplicationLogger.log_exception(logger, e, {"route_handler": func.__name__})
            raise HTTPException(
                status_code=500,
                detail={
                    "message": e.message,
                    "error_code": e.error_code.value,
                    "details": e.details
                }
            )
            
        except Exception as e:
            # Log unexpected errors
            ApplicationLogger.log_exception(
                logger, 
                e, 
                {"route_handler": func.__name__, "unexpected": True}
            )
            raise HTTPException(
                status_code=500,
                detail={
                    "message": "Internal server error",
                    "error_code": ErrorCode.INTERNAL_ERROR.value
                }
            )
    
    return wrapper


def log_request_response(func: Callable) -> Callable:
    """
    Decorator to log API requests and responses for monitoring
    """
    @wraps(func)
    async def wrapper(request: Request = None, *args, **kwargs):
        start_time = time.time()
        
        # Extract request info
        method = request.method if request else "UNKNOWN"
        path = str(request.url.path) if request else "UNKNOWN"
        
        try:
            result = await func(*args, **kwargs)
            
            # Log successful request
            duration_ms = (time.time() - start_time) * 1000
            ApplicationLogger.log_api_request(
                logger=logger,
                method=method,
                path=path,
                status_code=200,
                duration_ms=duration_ms
            )
            
            return result
            
        except HTTPException as e:
            # Log HTTP exceptions with status code
            duration_ms = (time.time() - start_time) * 1000
            ApplicationLogger.log_api_request(
                logger=logger,
                method=method,
                path=path,
                status_code=e.status_code,
                duration_ms=duration_ms
            )
            raise
            
        except Exception as e:
            # Log unexpected errors
            duration_ms = (time.time() - start_time) * 1000
            ApplicationLogger.log_api_request(
                logger=logger,
                method=method,
                path=path,
                status_code=500,
                duration_ms=duration_ms
            )
            raise
    
    return wrapper


