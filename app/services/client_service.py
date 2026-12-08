from __future__ import annotations

import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.dependencies.authentication import (
    require_client_owner,
    require_experiment_owner,
)
from app.models.client import Client
from app.models.experiment import Experiment, ExperimentStatus
from app.models.user import User
from app.schemas.client import ClientRegister, ClientUpdate
from app.utils.security import generate_client_token, hash_client_token


def register_client(db: Session, payload: ClientRegister) -> tuple[Client, str]:
    experiment = db.get(Experiment, payload.experiment_id)
    if experiment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Experiment not found"
        )
    if experiment.status in {ExperimentStatus.STOPPED, ExperimentStatus.ABORTED}:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot register a client for a stopped or aborted experiment",
        )

    existing = db.scalar(
        select(Client).where(
            Client.experiment_id == payload.experiment_id,
            Client.client_name == payload.client_name,
        )
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A client with this name is already registered for the experiment",
        )

    token = generate_client_token()
    client = Client(
        experiment_id=payload.experiment_id,
        client_name=payload.client_name,
        client_token_hash=hash_client_token(token),
        os_name=payload.os_name,
        os_version=payload.os_version,
        client_version=payload.client_version,
    )
    db.add(client)
    db.flush()
    return client, token


def list_clients(
    db: Session, experiment_id: uuid.UUID, user: User
) -> list[Client]:
    require_experiment_owner(db, experiment_id, user)
    return list(
        db.scalars(
            select(Client)
            .where(Client.experiment_id == experiment_id)
            .order_by(Client.registered_at)
        ).all()
    )


def get_client(db: Session, client_id: uuid.UUID, user: User) -> Client:
    return require_client_owner(db, client_id, user)


def update_client(db: Session, client: Client, payload: ClientUpdate) -> Client:
    if payload.client_name is not None and payload.client_name != client.client_name:
        existing = db.scalar(
            select(Client).where(
                Client.experiment_id == client.experiment_id,
                Client.client_name == payload.client_name,
            )
        )
        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A client with this name is already registered for the experiment",
            )
        client.client_name = payload.client_name

    if payload.os_name is not None:
        client.os_name = payload.os_name
    if payload.os_version is not None:
        client.os_version = payload.os_version
    if payload.client_version is not None:
        client.client_version = payload.client_version

    db.flush()
    return client
