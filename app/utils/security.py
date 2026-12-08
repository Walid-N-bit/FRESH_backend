"""Password hashing, JWT and opaque client-token helpers."""

from __future__ import annotations

import hashlib
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from app.config import settings

HASHER = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return HASHER.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    return HASHER.verify(password, hashed_password)


def create_access_token(subject: str) -> str:
    expiration = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXP_MIN
    )
    payload = {"sub": subject, "exp": expiration}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGO)


def decode_access_token(token: str) -> dict:
    return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGO])


def generate_client_token() -> str:
    return secrets.token_urlsafe(settings.CLIENT_TOKEN_BYTES)


def hash_client_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()
