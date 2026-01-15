"""
Core configuration module.
Uses pydantic-settings for type-safe environment variable loading.
"""
from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    Memory-efficient: Uses lru_cache for singleton pattern.
    """
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )
    
    # Database
    database_url: str = "postgresql+asyncpg://user:password@localhost:5432/health_db"
    db_pool_size: int = 5  # Limited for 8GB RAM optimization
    db_max_overflow: int = 2
    
    # Redis
    redis_url: str = "redis://localhost:6379/0"
    cache_ttl_seconds: int = 900  # 15 minutes
    
    # MLflow
    mlflow_tracking_uri: str = "http://localhost:5000"
    
    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    debug: bool = False
    
    # Security
    secret_key: str = "change-me-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Google OAuth
    google_client_id: str | None = None
    google_client_secret: str | None = None
    
    # ML Engine
    batch_size: int = 1000  # Batch processing for memory efficiency
    
    # Environment
    environment: Literal["development", "staging", "production"] = "development"


@lru_cache
def get_settings() -> Settings:
    """
    Cached settings loader.
    Returns a singleton Settings instance to avoid repeated env parsing.
    """
    return Settings()
