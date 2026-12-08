"""Small validation helpers shared by services and endpoints."""

from __future__ import annotations

import hashlib
import re

from fastapi import HTTPException, status

_CHECKSUM_RE = re.compile(r"^[0-9a-fA-F]{64}$")
_PATH_IDENTIFIER_RE = re.compile(r"^[A-Za-z0-9._:\-/]{1,64}$")


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def normalize_checksum(value: str | None) -> str | None:
    if value is None:
        return None
    if not _CHECKSUM_RE.match(value):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="checksum_sha256 must be a 64 character hexadecimal SHA-256 digest",
        )
    return value.lower()


def validate_path_identifier(value: str) -> str:
    value = value.strip()
    if not _PATH_IDENTIFIER_RE.match(value):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Invalid path_identifier",
        )
    return value


def enforce_payload_size(size: int, maximum: int) -> None:
    if size > maximum:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail=f"Application payload exceeds the maximum of {maximum} bytes",
        )
