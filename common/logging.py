"""
Shared logging utilities for consistent logging across the application
"""

import logging
import json
import sys
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path

from .exceptions import BaseApplicationError


class JSONFormatter(logging.Formatter):
    """Custom JSON formatter for structured logging"""
    
    def format(self, record: logging.LogRecord) -> str:
        log_entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }
        
        # Add exception details if present
        if record.exc_info:
            log_entry["exception"] = {
                "type": record.exc_info[0].__name__ if record.exc_info[0] else None,
                "message": str(record.exc_info[1]) if record.exc_info[1] else None,
                "traceback": self.formatException(record.exc_info)
            }
        
        # Add custom fields from extra
        for key, value in record.__dict__.items():
            if key not in ['name', 'msg', 'args', 'levelname', 'levelno', 'pathname', 
                          'filename', 'module', 'exc_info', 'exc_text', 'stack_info',
                          'lineno', 'funcName', 'created', 'msecs', 'relativeCreated',
                          'thread', 'threadName', 'processName', 'process', 'message']:
                log_entry[key] = value
        
        return json.dumps(log_entry, default=str)


class ApplicationLogger:
    """
    Centralized logger for the application
    Provides consistent logging patterns and structured output
    """
    
    _loggers: Dict[str, logging.Logger] = {}
    _configured = False
    
    @classmethod
    def setup_logging(
        cls, 
        level: str = "INFO",
        format_type: str = "json",  # "json" or "text"
        log_file: Optional[str] = None
    ):
        """Configure application-wide logging"""
        if cls._configured:
            return
        
        # Set root logger level
        logging.getLogger().setLevel(getattr(logging, level.upper()))
        
        # Create console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, level.upper()))
        
        # Set formatter
        if format_type == "json":
            formatter = JSONFormatter()
        else:
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
        
        console_handler.setFormatter(formatter)
        
        # Add to root logger
        root_logger = logging.getLogger()
        root_logger.addHandler(console_handler)
        
        # Add file handler if specified
        if log_file:
            log_path = Path(log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)
            
            file_handler = logging.FileHandler(log_file)
            file_handler.setLevel(getattr(logging, level.upper()))
            file_handler.setFormatter(formatter)
            root_logger.addHandler(file_handler)
        
        cls._configured = True
    
    @classmethod
    def get_logger(cls, name: str) -> logging.Logger:
        """Get a logger instance for a specific module"""
        if name not in cls._loggers:
            cls._loggers[name] = logging.getLogger(name)
        return cls._loggers[name]
    
    @classmethod
    def log_exception(
        cls, 
        logger: logging.Logger, 
        exception: Exception, 
        context: Optional[Dict[str, Any]] = None
    ):
        """Log exceptions with additional context"""
        extra = context or {}
        
        if isinstance(exception, BaseApplicationError):
            # Structured logging for our custom exceptions
            extra.update({
                "error_code": exception.error_code.value,
                "error_details": exception.details,
                "error_type": exception.__class__.__name__
            })
            logger.error(
                f"Application error: {exception.message}",
                exc_info=exception.cause,
                extra=extra
            )
        else:
            # Standard logging for other exceptions
            logger.error(
                f"Unexpected error: {str(exception)}",
                exc_info=True,
                extra=extra
            )
    
    @classmethod
    def log_api_request(
        cls,
        logger: logging.Logger,
        method: str,
        path: str,
        status_code: int,
        duration_ms: float,
        user_id: Optional[str] = None
    ):
        """Log API requests with structured data"""
        logger.info(
            f"{method} {path} - {status_code}",
            extra={
                "api_method": method,
                "api_path": path,
                "api_status": status_code,
                "api_duration_ms": duration_ms,
                "user_id": user_id
            }
        )
    
    @classmethod
    def log_service_call(
        cls,
        logger: logging.Logger,
        service_name: str,
        operation: str,
        duration_ms: float,
        success: bool,
        details: Optional[Dict[str, Any]] = None
    ):
        """Log service calls with performance metrics"""
        level = logging.INFO if success else logging.WARNING
        message = f"{service_name}.{operation} {'succeeded' if success else 'failed'}"
        
        extra = {
            "service_name": service_name,
            "service_operation": operation,
            "service_duration_ms": duration_ms,
            "service_success": success
        }
        
        if details:
            extra["service_details"] = details
        
        logger.log(level, message, extra=extra)