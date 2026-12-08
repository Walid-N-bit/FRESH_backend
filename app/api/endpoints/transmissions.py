from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.authentication import get_current_active_user, get_current_client
from app.models.client import Client
from app.models.transmission import Transmission
from app.models.user import User
from app.schemas.transmission import TransmissionCreate, TransmissionRead
from app.services import event_service, measurement_service

router = APIRouter(prefix="/transmissions", tags=["Transmissions"])


@router.post("", response_model=TransmissionRead, status_code=status.HTTP_201_CREATED)
def create_transmission(
    payload: TransmissionCreate,
    client: Client = Depends(get_current_client),
    db: Session = Depends(get_db),
) -> Transmission:
    transmission, _ = event_service.ingest_transmission(db, client, payload)
    db.commit()
    return transmission


@router.post(
    "/batch",
    response_model=list[TransmissionRead],
    status_code=status.HTTP_201_CREATED,
)
def create_transmissions(
    payloads: list[TransmissionCreate],
    client: Client = Depends(get_current_client),
    db: Session = Depends(get_db),
) -> list[Transmission]:
    transmissions = [
        event_service.ingest_transmission(db, client, payload)[0]
        for payload in payloads
    ]
    db.commit()
    return transmissions


@router.get("", response_model=list[TransmissionRead])
def list_transmissions(
    experiment_id: uuid.UUID = Query(...),
    client_id: uuid.UUID | None = Query(default=None),
    update_id: uuid.UUID | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> list[Transmission]:
    return measurement_service.list_transmissions(
        db,
        experiment_id,
        current_user,
        client_id=client_id,
        update_id=update_id,
        limit=limit,
        offset=offset,
    )
