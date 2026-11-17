from fastapi import logger
from dotenv import load_dotenv
import os
from datetime import timezone
import secrets
import logging

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


def get_env_vars() -> dict[str, str]:
    env_vars = {}
    keys = ["ACCESS_TOKEN_EXP_MIN", "JWT_ALGO", "DATABASE_URL"]
    load_dotenv()
    ENV = os.environ.get("ENV", "development")
    if "SECRET_KEY" not in os.environ:
        if ENV == "production":
            raise RuntimeError("SECRET_KEY must be set in production")
        env_vars["SECRET_KEY"] = secrets.token_hex(32)
        logger.warning("Ephemeral SECRET_KEY generated for development")
    else:
        env_vars["SECRET_KEY"] = os.environ.get("SECRET_KEY")

    for k in keys:
        env_vars[k] = os.environ.get(k)

    return env_vars


VARS = get_env_vars()

SECRET_KEY = VARS.get("SECRET_KEY")
ACCESS_TOKEN_EXP_MIN = int(VARS.get("ACCESS_TOKEN_EXP_MIN"))
JWT_ALGO = VARS.get("JWT_ALGO")
DATABASE_URL = VARS.get("DATABASE_URL")

TIMEZONE = timezone.utc
_401_HEADER = {"WWW-Authenticate": "Bearer"}
