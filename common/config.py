"""
Shared configuration utilities
"""

from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class ApplicationConfig(BaseSettings):
    """Application-wide configuration"""

    # OpenAI settings
    openai_api_key: str = Field(default="demo-key", env="OPENAI_API_KEY")

    # Anthropic settings
    anthropic_api_key: Optional[str] = Field(default=None, env="ANTHROPIC_API_KEY")

    # Application settings
    app_name: str = Field(default="Brand Identity Generator", env="APP_NAME")
    app_version: str = Field(default="1.0.0", env="APP_VERSION")
    app_env: str = Field(default="development", env="APP_ENV")
    debug: bool = Field(default=True, env="DEBUG")

    # API settings
    api_host: str = Field(default="0.0.0.0", env="API_HOST")
    api_port: int = Field(default=8000, env="API_PORT")
    api_reload: bool = Field(default=True, env="API_RELOAD")

    # Logging settings
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_format: str = Field(default="json", env="LOG_FORMAT")  # "json" or "text"
    log_file: Optional[str] = Field(default=None, env="LOG_FILE")

    # Firecrawl settings
    firecrawl_api_key: Optional[str] = Field(default=None, env="FIRECRAWL_API_KEY")

    # Logfire settings
    logfire_token: Optional[str] = Field(default=None, env="LOGFIRE_TOKEN")
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Global config instance
config = ApplicationConfig()
