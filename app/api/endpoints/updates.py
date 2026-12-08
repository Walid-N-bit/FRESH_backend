from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.authentication import get_current_active_user, get_current_client
from app.models.client import Client
from app.models.update import Update
from app.models.user import User
from app.schemas.update import UpdateCreate, UpdateRead
from app.services import event_service, measurement_service

router = APIRouter(prefix="/updates", tags=["Updates"])


@router.post("", response_model=UpdateRead, status_code=status.HTTP_201_CREATED)
def create_update(
    payload: UpdateCreate,
    client: Client = Depends(get_current_client),
    db: Session = Depends(get_db),
) -> Update:
    update, _ = event_service.ingest_update(db, client, payload)
    db.commit()
    return update


@router.post(
    "/batch", response_model=list[UpdateRead], status_code=status.HTTP_201_CREATED
)
def create_updates(
    payloads: list[UpdateCreate],
    client: Client = Depends(get_current_client),
    db: Session = Depends(get_db),
) -> list[Update]:
    updates = [event_service.ingest_update(db, client, payload)[0] for payload in payloads]
    db.commit()
    return updates


@router.get("", response_model=list[UpdateRead])
def list_updates(
    experiment_id: uuid.UUID = Query(...),
    client_id: uuid.UUID | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> list[Update]:
    return measurement_service.list_updates(
        db,
        experiment_id,
        current_user,
        client_id=client_id,
        limit=limit,
        offset=offset,
    )
