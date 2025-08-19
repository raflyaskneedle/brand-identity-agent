"""
Shared response utilities for consistent API responses
"""

from typing import Any, Dict, List, Optional, TypeVar, Generic
from datetime import datetime
from pydantic import BaseModel, Field
from uuid import UUID

T = TypeVar('T')


class BaseResponse(BaseModel, Generic[T]):
    """Base response model for all API responses"""
    success: bool = Field(..., description="Whether the operation was successful")
    message: str = Field(..., description="Human-readable message")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Response timestamp")
    data: Optional[T] = Field(None, description="Response data")


class SuccessResponse(BaseResponse[T]):
    """Standard success response"""
    success: bool = Field(default=True, description="Always true for success responses")
    
    @classmethod
    def create(cls, message: str, data: Optional[T] = None) -> "SuccessResponse[T]":
        """Create a success response"""
        return cls(message=message, data=data)


class ErrorResponse(BaseResponse[None]):
    """Standard error response"""
    success: bool = Field(default=False, description="Always false for error responses")
    error_code: str = Field(..., description="Error code for programmatic handling")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")
    
    @classmethod
    def create(
        cls, 
        message: str, 
        error_code: str, 
        details: Optional[Dict[str, Any]] = None
    ) -> "ErrorResponse":
        """Create an error response"""
        return cls(message=message, error_code=error_code, details=details)



class ResponseBuilder:
    """Utility class for building consistent responses"""
    
    @staticmethod
    def success(message: str, data: Any = None) -> SuccessResponse:
        """Build a success response"""
        return SuccessResponse.create(message=message, data=data)
    
    @staticmethod
    def error(message: str, error_code: str, details: Optional[Dict[str, Any]] = None) -> ErrorResponse:
        """Build an error response"""
        return ErrorResponse.create(message=message, error_code=error_code, details=details)
