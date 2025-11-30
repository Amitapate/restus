"""Application configuration settings."""
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Supabase Configuration
    supabase_url: str = "https://zzpyccrhyfroievipukx.supabase.co"
    supabase_key: str = "placeholder-key"
    supabase_service_key: Optional[str] = None

    # Database Configuration (Direct PostgreSQL connection)
    database_url: str = "postgresql://user:password@localhost:5432/dbname"

    # Redis Configuration
    redis_url: str = "redis://localhost:6379/0"

    # Application Settings
    environment: str = "development"
    debug: bool = True
    secret_key: str = "dev-secret-key-change-in-production-min-32-chars"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # API Rate Limiting
    rate_limit_per_minute: int = 60

    # ML Service URLs (for future use)
    ml_service_url: str = "http://localhost:8001"
    sandbox_service_url: str = "http://localhost:8002"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


# Global settings instance
settings = Settings()

