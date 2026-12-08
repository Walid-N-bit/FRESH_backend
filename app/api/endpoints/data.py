"""Experimental application-data reception.

This endpoint is the application-transmission path.  It measures reception,
returns the server-side observations and discards the payload.  It does not
write the payload or a reception record to the database; the client combines
the returned measurements with its own and uploads them to the persistence
API.

The endpoint intentionally performs no database lookup so that the
transmission path stays independent of persistence latency.  Correlation is
carried by the identifiers in the request and the response; ownership is
enforced when the combined record is uploaded.
"""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query, Request

from app.config import settings
from app.dependencies.authentication import get_current_client
from app.models.client import Client
from app.schemas.data import DataReceptionResponse
from app.services.data_service import evaluate_payload, read_payload
from app.utils.timestamps import utcnow
from app.utils.validation import normalize_checksum, validate_path_identifier

router = APIRouter(prefix="/data", tags=["Experimental Data"])


@router.post("", response_model=DataReceptionResponse)
async def receive_data(
    request: Request,
    update_id: uuid.UUID = Query(...),
    transmission_id: uuid.UUID = Query(...),
    path_identifier: str = Query(..., min_length=1, max_length=64),
    checksum_sha256: str | None = Query(default=None),
    client: Client = Depends(get_current_client),
) -> DataReceptionResponse:
    # Capture the server-side arrival time before doing any further work.
    server_received_at = utcnow()

    path_identifier = validate_path_identifier(path_identifier)
    expected_checksum = normalize_checksum(checksum_sha256)

    payload = await read_payload(request, settings.MAX_PAYLOAD_BYTES)
    size, digest, integrity_valid = evaluate_payload(payload, expected_checksum)

    return DataReceptionResponse(
        status="received",
        update_id=update_id,
        transmission_id=transmission_id,
        path_identifier=path_identifier,
        server_received_at=server_received_at,
        received_payload_size=size,
        integrity_valid=integrity_valid,
        checksum_sha256=digest,
    )
