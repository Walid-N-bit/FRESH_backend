"""Application configuration.

Configuration is read from environment variables (and an optional ``.env``
file).  The names of the variables used by the original project
(``SECRET_KEY``, ``JWT_ALGO``, ``ACCESS_TOKEN_EXP_MIN`` and
``DATABASE_URL``) are preserved so existing deployments keep working.
"""

from __future__ import annotations

import logging
import secrets

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

logger = logging.getLogger(__name__)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- Runtime ---------------------------------------------------------
    ENV: str = "development"
    LOG_LEVEL: str = "INFO"

    # --- Security --------------------------------------------------------
    SECRET_KEY: str | None = None
    JWT_ALGO: str = "HS256"
    ACCESS_TOKEN_EXP_MIN: int = 360
    # Number of random bytes used to generate a client token.
    CLIENT_TOKEN_BYTES: int = 32

    # --- Database --------------------------------------------------------
    DATABASE_URL: str = (
        "postgresql+psycopg://postgres:mypass@localhost:5555/postgres"
    )
    DB_ECHO: bool = False

    # --- Experimental data reception ------------------------------------
    # Hard upper bound for an application payload accepted by POST /data.
    MAX_PAYLOAD_BYTES: int = Field(default=10 * 1024 * 1024, gt=0)

    # --- CORS ------------------------------------------------------------
    # Comma separated list of allowed origins. "*" allows every origin.
    CORS_ORIGINS: str = "*"

    @field_validator("SECRET_KEY")
    @classmethod
    def _validate_secret_key(cls, value: str | None) -> str | None:
        return value or None

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def is_production(self) -> bool:
        return self.ENV.lower() in {"production", "prod"}


def _load_settings() -> Settings:
    settings = Settings()

    logging.basicConfig(
        level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )

    if not settings.SECRET_KEY:
        if settings.is_production:
            raise RuntimeError("SECRET_KEY must be set in production")
        settings.SECRET_KEY = secrets.token_hex(32)
        logger.warning("Ephemeral SECRET_KEY generated for development")

    return settings


settings = _load_settings()

# Backwards-compatible module-level names used by the previous code base.
SECRET_KEY = settings.SECRET_KEY
JWT_ALGO = settings.JWT_ALGO
ACCESS_TOKEN_EXP_MIN = settings.ACCESS_TOKEN_EXP_MIN
DATABASE_URL = settings.DATABASE_URL
_401_HEADER = {"WWW-Authenticate": "Bearer"}
