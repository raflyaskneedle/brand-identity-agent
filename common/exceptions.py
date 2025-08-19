"""
Shared base exceptions for the entire application
These provide consistent error handling patterns across all modules
"""

from typing import Optional, Dict, Any
from enum import Enum


class ErrorCode(Enum):
    """Standard error codes used across the application"""
    
    # General errors (1000-1999)
    INTERNAL_ERROR = "INTERNAL_ERROR"
    VALIDATION_ERROR = "VALIDATION_ERROR"
    NOT_FOUND = "NOT_FOUND"
    
    # Service errors (2000-2999)  
    SERVICE_UNAVAILABLE = "SERVICE_UNAVAILABLE"
    EXTERNAL_API_ERROR = "EXTERNAL_API_ERROR"
    
    # Business logic errors (3000-3999)
    BUSINESS_RULE_VIOLATION = "BUSINESS_RULE_VIOLATION"
    DUPLICATE_RESOURCE = "DUPLICATE_RESOURCE"
    
    # LLM/AI errors (4000-4999)
    LLM_SERVICE_ERROR = "LLM_SERVICE_ERROR"
    AI_GENERATION_FAILED = "AI_GENERATION_FAILED"


class BaseApplicationError(Exception):
    """
    Base exception for all application errors
    Provides consistent structure and logging capabilities
    """
    
    def __init__(
        self, 
        message: str,
        error_code: ErrorCode = ErrorCode.INTERNAL_ERROR,
        details: Optional[Dict[str, Any]] = None,
        cause: Optional[Exception] = None
    ):
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        self.cause = cause
        super().__init__(self.message)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert exception to dictionary for logging/API responses"""
        return {
            "message": self.message,
            "error_code": self.error_code.value,
            "details": self.details,
            "type": self.__class__.__name__
        }
    
    def __str__(self) -> str:
        return f"{self.error_code.value}: {self.message}"


class ValidationError(BaseApplicationError):
    """Raised when input validation fails"""
    
    def __init__(self, field: str, reason: str, value: Any = None):
        super().__init__(
            message=f"Validation failed for field '{field}': {reason}",
            error_code=ErrorCode.VALIDATION_ERROR,
            details={"field": field, "reason": reason, "value": str(value) if value else None}
        )
        self.field = field
        self.reason = reason
        self.value = value


class BusinessRuleError(BaseApplicationError):
    """Raised when business rules are violated"""
    
    def __init__(self, rule: str, context: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=f"Business rule violated: {rule}",
            error_code=ErrorCode.BUSINESS_RULE_VIOLATION,
            details={"rule": rule, "context": context or {}}
        )
        self.rule = rule


class ServiceError(BaseApplicationError):
    """Base class for service-related errors"""
    
    def __init__(self, service_name: str, reason: str, cause: Optional[Exception] = None):
        super().__init__(
            message=f"Service '{service_name}' error: {reason}",
            error_code=ErrorCode.SERVICE_UNAVAILABLE,
            details={"service": service_name, "reason": reason},
            cause=cause
        )
        self.service_name = service_name


class ExternalAPIError(ServiceError):
    """Raised when external API calls fail"""
    
    def __init__(self, api_name: str, status_code: Optional[int] = None, response: Optional[str] = None):
        details = {"api": api_name}
        if status_code:
            details["status_code"] = status_code
        if response:
            details["response"] = response
            
        super().__init__(
            service_name=api_name,
            reason=f"HTTP {status_code}" if status_code else "API call failed"
        )
        self.error_code = ErrorCode.EXTERNAL_API_ERROR
        self.details.update(details)


class LLMServiceError(ServiceError):
    """Raised when LLM/AI services fail"""
    
    def __init__(self, provider: str, operation: str, reason: str):
        super().__init__(
            service_name=f"LLM({provider})",
            reason=f"{operation} failed: {reason}"
        )
        self.error_code = ErrorCode.LLM_SERVICE_ERROR
        self.details.update({"provider": provider, "operation": operation})


class NotFoundError(BaseApplicationError):
    """Raised when requested resource is not found"""
    
    def __init__(self, resource_type: str, identifier: str):
        super().__init__(
            message=f"{resource_type} not found: {identifier}",
            error_code=ErrorCode.NOT_FOUND,
            details={"resource_type": resource_type, "identifier": identifier}
        )
        self.resource_type = resource_type
        self.identifier = identifier