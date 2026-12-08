from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.authentication import get_current_active_user
from app.models.client import Client
from app.models.path import Path
from app.models.user import User
from app.schemas.client import (
    ClientRead,
    ClientRegister,
    ClientRegistered,
    ClientUpdate,
)
from app.schemas.path import PathRead
from app.services import client_service, path_service

router = APIRouter(prefix="/clients", tags=["Clients"])


@router.post(
    "/register", response_model=ClientRegistered, status_code=status.HTTP_201_CREATED
)
def register_client(payload: ClientRegister, db: Session = Depends(get_db)) -> ClientRegistered:
    client, token = client_service.register_client(db, payload)
    db.commit()
    return ClientRegistered(
        client=ClientRead.model_validate(client), client_token=token
    )


@router.get("", response_model=list[ClientRead])
def list_clients(
    experiment_id: uuid.UUID = Query(...),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> list[Client]:
    return client_service.list_clients(db, experiment_id, current_user)


@router.get("/{client_id}", response_model=ClientRead)
def get_client(
    client_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Client:
    return client_service.get_client(db, client_id, current_user)


@router.patch("/{client_id}", response_model=ClientRead)
def update_client(
    client_id: uuid.UUID,
    payload: ClientUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Client:
    client = client_service.get_client(db, client_id, current_user)
    client = client_service.update_client(db, client, payload)
    db.commit()
    return client


@router.get("/{client_id}/paths", response_model=list[PathRead])
def list_client_paths(
    client_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> list[Path]:
    return path_service.list_paths(db, client_id, current_user)
