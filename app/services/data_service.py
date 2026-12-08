"""In-memory handling of application payloads received on ``POST /data``."""

from __future__ import annotations

from fastapi import HTTPException, Request, status

from app.utils.validation import sha256_hex


async def read_payload(request: Request, maximum_bytes: int) -> bytes:
    """Read the raw request body while enforcing the payload-size limit.

    The payload is kept in memory only; it is never written to disk or stored
    in the database.
    """
    chunks: list[bytes] = []
    total = 0
    async for chunk in request.stream():
        total += len(chunk)
        if total > maximum_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                detail=(
                    "Application payload exceeds the maximum of "
                    f"{maximum_bytes} bytes"
                ),
            )
        chunks.append(chunk)
    return b"".join(chunks)


def evaluate_payload(
    payload: bytes, expected_checksum: str | None
) -> tuple[int, str, bool | None]:
    """Return ``(size, sha256, integrity_valid)`` for a received payload."""
    size = len(payload)
    digest = sha256_hex(payload)
    integrity = None if expected_checksum is None else digest == expected_checksum
    return size, digest, integrity
