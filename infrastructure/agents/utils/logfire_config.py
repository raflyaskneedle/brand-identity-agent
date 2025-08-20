"""
Logfire configuration for AI agents monitoring and observability
"""

import logfire
from common.config import config
from common.logging import ApplicationLogger


def configure_logfire() -> None:
    """
    Configure Logfire for Pydantic AI instrumentation and monitoring
    """
    logger = ApplicationLogger.get_logger(__name__)

    try:
        # Configure logfire with project token
        logfire.configure(token=config.logfire_token)

        # Instrument Pydantic AI for automatic tracing
        logfire.instrument_pydantic_ai()

        # Instrument OpenAI for API call monitoring
        logfire.instrument_openai()

        # Instrument HTTP requests for web scraping monitoring
        logfire.instrument_httpx()

        logger.info("Logfire configured successfully for AI agents monitoring")

    except Exception as e:
        logger.error(f"Failed to configure Logfire: {str(e)}")
        # Don't raise exception to prevent app startup failure
        logger.warning("Continuing without Logfire monitoring")


def log_agent_execution(agent_name: str, operation: str, **kwargs) -> None:
    """
    Log agent execution with structured data

    Args:
        agent_name: Name of the AI agent
        operation: Operation being performed
        **kwargs: Additional context data
    """
    with logfire.span(f"agent.{agent_name}.{operation}", **kwargs) as span:
        span.set_attribute("agent.name", agent_name)
        span.set_attribute("agent.operation", operation)
        for key, value in kwargs.items():
            span.set_attribute(f"agent.{key}", str(value))


def log_tool_usage(tool_name: str, **kwargs) -> None:
    """
    Log tool usage with context

    Args:
        tool_name: Name of the tool being used
        **kwargs: Additional context data
    """
    with logfire.span(f"tool.{tool_name}", **kwargs) as span:
        span.set_attribute("tool.name", tool_name)
        for key, value in kwargs.items():
            span.set_attribute(f"tool.{key}", str(value))
