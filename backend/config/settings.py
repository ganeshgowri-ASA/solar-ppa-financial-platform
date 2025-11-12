"""Application configuration and settings."""

from functools import lru_cache
from typing import List, Optional
from pydantic import Field, validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application
    app_name: str = Field(default="Solar PPA Financial Platform", env="APP_NAME")
    app_version: str = Field(default="1.0.0", env="APP_VERSION")
    environment: str = Field(default="development", env="ENVIRONMENT")
    debug: bool = Field(default=False, env="DEBUG")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")

    # Server
    api_host: str = Field(default="0.0.0.0", env="API_HOST")
    api_port: int = Field(default=8000, env="API_PORT")
    frontend_host: str = Field(default="0.0.0.0", env="FRONTEND_HOST")
    frontend_port: int = Field(default=8501, env="FRONTEND_PORT")

    # Database
    database_url: str = Field(
        default="postgresql://postgres:password@localhost:5432/solar_ppa_db",
        env="DATABASE_URL"
    )
    database_pool_size: int = Field(default=10, env="DATABASE_POOL_SIZE")
    database_max_overflow: int = Field(default=20, env="DATABASE_MAX_OVERFLOW")

    # Redis
    redis_url: str = Field(default="redis://localhost:6379/0", env="REDIS_URL")
    redis_cache_ttl: int = Field(default=3600, env="REDIS_CACHE_TTL")

    # Weather APIs
    openweathermap_api_key: Optional[str] = Field(default=None, env="OPENWEATHERMAP_API_KEY")
    weatherapi_key: Optional[str] = Field(default=None, env="WEATHERAPI_KEY")
    visual_crossing_api_key: Optional[str] = Field(default=None, env="VISUAL_CROSSING_API_KEY")
    nrel_api_key: Optional[str] = Field(default=None, env="NREL_API_KEY")

    # Geospatial APIs
    google_maps_api_key: Optional[str] = Field(default=None, env="GOOGLE_MAPS_API_KEY")
    mapbox_api_key: Optional[str] = Field(default=None, env="MAPBOX_API_KEY")

    # AI Services
    openai_api_key: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
    anthropic_api_key: Optional[str] = Field(default=None, env="ANTHROPIC_API_KEY")
    ai_model: str = Field(default="gpt-4-turbo-preview", env="AI_MODEL")
    ai_temperature: float = Field(default=0.7, env="AI_TEMPERATURE")
    ai_max_tokens: int = Field(default=4096, env="AI_MAX_TOKENS")

    # Security
    secret_key: str = Field(default="change-this-secret-key", env="SECRET_KEY")
    algorithm: str = Field(default="HS256", env="ALGORITHM")
    access_token_expire_minutes: int = Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")

    # CORS
    cors_origins: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:8501"],
        env="CORS_ORIGINS"
    )

    # File Storage
    upload_dir: str = Field(default="data/uploads", env="UPLOAD_DIR")
    report_dir: str = Field(default="data/reports", env="REPORT_DIR")
    cache_dir: str = Field(default="data/cache", env="CACHE_DIR")
    max_upload_size: int = Field(default=52428800, env="MAX_UPLOAD_SIZE")  # 50MB

    # Email
    smtp_host: str = Field(default="smtp.gmail.com", env="SMTP_HOST")
    smtp_port: int = Field(default=587, env="SMTP_PORT")
    smtp_user: Optional[str] = Field(default=None, env="SMTP_USER")
    smtp_password: Optional[str] = Field(default=None, env="SMTP_PASSWORD")
    smtp_from: str = Field(default="noreply@solarppa.com", env="SMTP_FROM")

    # Analysis Parameters
    default_latitude: float = Field(default=28.6139, env="DEFAULT_LATITUDE")
    default_longitude: float = Field(default=77.2090, env="DEFAULT_LONGITUDE")
    default_timezone: str = Field(default="Asia/Kolkata", env="DEFAULT_TIMEZONE")
    solar_panel_efficiency: float = Field(default=0.20, env="SOLAR_PANEL_EFFICIENCY")
    system_losses: float = Field(default=0.14, env="SYSTEM_LOSSES")
    performance_ratio: float = Field(default=0.85, env="PERFORMANCE_RATIO")

    # Shadow Analysis
    shadow_analysis_resolution: int = Field(default=100, env="SHADOW_ANALYSIS_RESOLUTION")
    shadow_time_step_minutes: int = Field(default=30, env="SHADOW_TIME_STEP_MINUTES")
    shadow_analysis_days: List[int] = Field(default=[1, 15], env="SHADOW_ANALYSIS_DAYS")

    # Risk Assessment
    cyclone_risk_distance_km: float = Field(default=100, env="CYCLONE_RISK_DISTANCE_KM")
    earthquake_risk_distance_km: float = Field(default=50, env="EARTHQUAKE_RISK_DISTANCE_KM")
    flood_risk_buffer_km: float = Field(default=10, env="FLOOD_RISK_BUFFER_KM")

    # Financial Defaults
    default_discount_rate: float = Field(default=0.08, env="DEFAULT_DISCOUNT_RATE")
    default_inflation_rate: float = Field(default=0.06, env="DEFAULT_INFLATION_RATE")
    default_electricity_tariff: float = Field(default=0.08, env="DEFAULT_ELECTRICITY_TARIFF")
    default_ppa_duration_years: int = Field(default=25, env="DEFAULT_PPA_DURATION_YEARS")
    default_degradation_rate: float = Field(default=0.005, env="DEFAULT_DEGRADATION_RATE")

    # Monitoring
    enable_metrics: bool = Field(default=True, env="ENABLE_METRICS")
    metrics_port: int = Field(default=9090, env="METRICS_PORT")
    enable_tracing: bool = Field(default=False, env="ENABLE_TRACING")

    # Feature Flags
    enable_ai_orchestration: bool = Field(default=True, env="ENABLE_AI_ORCHESTRATION")
    enable_advanced_shadow_analysis: bool = Field(default=True, env="ENABLE_ADVANCED_SHADOW_ANALYSIS")
    enable_autocad_export: bool = Field(default=True, env="ENABLE_AUTOCAD_EXPORT")
    enable_3d_visualization: bool = Field(default=True, env="ENABLE_3D_VISUALIZATION")

    @validator("cors_origins", pre=True)
    def parse_cors_origins(cls, v):
        """Parse CORS origins from string or list."""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v

    @validator("shadow_analysis_days", pre=True)
    def parse_shadow_days(cls, v):
        """Parse shadow analysis days from string or list."""
        if isinstance(v, str):
            return [int(day.strip()) for day in v.split(",")]
        return v

    class Config:
        """Pydantic config."""
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
