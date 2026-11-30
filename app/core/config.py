"""
Enterprise Configuration Management for Nirmala Amritvayu (निर्मला अमृतवायु).
Centralizes environment variables, security policies, and performance settings.
"""

import os

from pydantic import BaseModel, Field


class Settings(BaseModel):
    app_name: str = "Nirmala Amritvayu (निर्मला अमृतवायु)"
    app_version: str = "2.2.0"
    app_description: str = (
        "Enterprise-grade GenAI-powered clean-air assistant helping families "
        "and communities navigate severe winter smog and urban air pollution."
    )
    environment: str = os.environ.get("ENVIRONMENT", "production")
    debug: bool = os.environ.get("DEBUG", "false").lower() == "true"

    # Security & CORS (never pairs wildcard '*' with credentials)
    allowed_origins: list[str] = Field(
        default_factory=lambda: [
            origin.strip()
            for origin in os.environ.get("ALLOWED_ORIGINS", "http://localhost:8000,http://127.0.0.1:8000").split(",")
            if origin.strip()
        ]
    )
    max_upload_size_bytes: int = 15 * 1024 * 1024  # 15MB encoded limit
    max_decoded_image_bytes: int = 10 * 1024 * 1024  # 10MB decoded image limit

    # Rate Limiting
    rate_limit_per_minute: int = int(os.environ.get("RATE_LIMIT_PER_MINUTE", "120"))
    ai_rate_limit_per_minute: int = int(os.environ.get("AI_RATE_LIMIT_PER_MINUTE", "30"))

    # Cache Control
    static_cache_max_age_seconds: int = 86400  # 24 hours
    static_cache_stale_seconds: int = 3600  # 1 hour

    @property
    def cors_allow_credentials(self) -> bool:
        """Disables credentialed CORS automatically if wildcard origin is configured."""
        return "*" not in self.allowed_origins


settings = Settings()
