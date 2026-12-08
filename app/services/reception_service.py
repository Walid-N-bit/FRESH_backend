from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.client import Client
from app.models.reception import Reception
from app.models.transmission import Transmission
from app.models.update import Update
from app.schemas.reception import ReceptionCreate
from app.services.path_service import resolve_path


def persist_reception(
    db: Session, client: Client, payload: ReceptionCreate
) -> tuple[Reception, bool]:
    """Persist one server-observed reception record.

    Returns ``(record, created)``; ``created`` is ``False`` when an event with
    the same client-generated event id was already stored.
    """
    update = db.get(Update, payload.update_id)
    if update is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Update not found"
        )
    if update.client_id != client.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Update does not belong to the authenticated client",
        )

    existing = db.scalar(
        select(Reception).where(Reception.event_id == payload.event_id)
    )
    if existing is not None:
        if existing.client_id != client.id or existing.update_id != update.id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Reception event id is already associated with another event",
            )
        return existing, False

    if payload.id is not None:
        existing_id = db.get(Reception, payload.id)
        if existing_id is not None:
            if (
                existing_id.event_id != payload.event_id
                or existing_id.client_id != client.id
                or existing_id.update_id != update.id
            ):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Reception id is already associated with another event",
                )
            return existing_id, False

    transmission: Transmission | None = None
    if payload.transmission_id is not None:
        transmission = db.get(Transmission, payload.transmission_id)
        if transmission is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Transmission not found",
            )
        if transmission.update_id != update.id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Transmission is not associated with the update",
            )

    path = resolve_path(db, client, payload.path_id, payload.path_identifier)
    if path is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=(
                f"Path '{payload.path_identifier}' is not registered for the client"
            ),
        )

    kwargs: dict = {
        "event_id": payload.event_id,
        "update_id": update.id,
        "client_id": client.id,
        "transmission_id": payload.transmission_id,
        "path_id": path.id,
        "path_identifier": path.path_identifier,
        "reception_time": payload.reception_time,
        "payload_size": payload.payload_size,
        "integrity_valid": payload.integrity_valid,
    }
    if payload.id is not None:
        kwargs["id"] = payload.id

    reception = Reception(**kwargs)
    db.add(reception)
    db.flush()
    return reception, True
