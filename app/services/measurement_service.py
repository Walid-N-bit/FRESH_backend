from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.dependencies.authentication import require_experiment_owner
from app.models.client import Client
from app.models.decision import Decision
from app.models.probe_observation import ProbeObservation
from app.models.reception import Reception
from app.models.transmission import Transmission
from app.models.update import Update
from app.models.user import User
from app.schemas.decision import DecisionRead
from app.schemas.measurement import MeasurementRecordRead
from app.schemas.reception import ReceptionRead
from app.schemas.transmission import TransmissionRead
from app.schemas.update import UpdateRead


def _apply_pagination(stmt, limit: int | None, offset: int):
    if offset:
        stmt = stmt.offset(offset)
    if limit is not None:
        stmt = stmt.limit(limit)
    return stmt


def list_updates(
    db: Session,
    experiment_id: uuid.UUID,
    user: User,
    *,
    client_id: uuid.UUID | None = None,
    limit: int | None = 100,
    offset: int = 0,
) -> list[Update]:
    require_experiment_owner(db, experiment_id, user)
    stmt = (
        select(Update)
        .join(Client, Update.client_id == Client.id)
        .where(Client.experiment_id == experiment_id)
        .order_by(Update.created_at)
    )
    if client_id is not None:
        stmt = stmt.where(Update.client_id == client_id)
    stmt = _apply_pagination(stmt, limit, offset)
    return list(db.scalars(stmt).all())


def list_decisions(
    db: Session,
    experiment_id: uuid.UUID,
    user: User,
    *,
    client_id: uuid.UUID | None = None,
    limit: int | None = 100,
    offset: int = 0,
) -> list[Decision]:
    require_experiment_owner(db, experiment_id, user)
    stmt = (
        select(Decision)
        .join(Update, Decision.update_id == Update.id)
        .join(Client, Update.client_id == Client.id)
        .where(Client.experiment_id == experiment_id)
        .order_by(Decision.decision_time)
    )
    if client_id is not None:
        stmt = stmt.where(Update.client_id == client_id)
    stmt = _apply_pagination(stmt, limit, offset)
    return list(db.scalars(stmt).all())


def list_transmissions(
    db: Session,
    experiment_id: uuid.UUID,
    user: User,
    *,
    client_id: uuid.UUID | None = None,
    update_id: uuid.UUID | None = None,
    limit: int | None = 100,
    offset: int = 0,
) -> list[Transmission]:
    require_experiment_owner(db, experiment_id, user)
    stmt = (
        select(Transmission)
        .join(Update, Transmission.update_id == Update.id)
        .join(Client, Update.client_id == Client.id)
        .where(Client.experiment_id == experiment_id)
        .order_by(Transmission.transmission_time)
    )
    if client_id is not None:
        stmt = stmt.where(Update.client_id == client_id)
    if update_id is not None:
        stmt = stmt.where(Transmission.update_id == update_id)
    stmt = _apply_pagination(stmt, limit, offset)
    return list(db.scalars(stmt).all())


def list_receptions(
    db: Session,
    experiment_id: uuid.UUID,
    user: User,
    *,
    client_id: uuid.UUID | None = None,
    update_id: uuid.UUID | None = None,
    limit: int | None = 100,
    offset: int = 0,
) -> list[Reception]:
    require_experiment_owner(db, experiment_id, user)
    stmt = (
        select(Reception)
        .join(Update, Reception.update_id == Update.id)
        .join(Client, Update.client_id == Client.id)
        .where(Client.experiment_id == experiment_id)
        .order_by(Reception.reception_time)
    )
    if client_id is not None:
        stmt = stmt.where(Reception.client_id == client_id)
    if update_id is not None:
        stmt = stmt.where(Reception.update_id == update_id)
    stmt = _apply_pagination(stmt, limit, offset)
    return list(db.scalars(stmt).all())


def list_probes(
    db: Session,
    experiment_id: uuid.UUID,
    user: User,
    *,
    client_id: uuid.UUID | None = None,
    path_id: uuid.UUID | None = None,
    limit: int | None = 100,
    offset: int = 0,
) -> list[ProbeObservation]:
    require_experiment_owner(db, experiment_id, user)
    stmt = (
        select(ProbeObservation)
        .join(Client, ProbeObservation.client_id == Client.id)
        .where(Client.experiment_id == experiment_id)
        .order_by(ProbeObservation.server_received_at)
    )
    if client_id is not None:
        stmt = stmt.where(ProbeObservation.client_id == client_id)
    if path_id is not None:
        stmt = stmt.where(ProbeObservation.path_id == path_id)
    stmt = _apply_pagination(stmt, limit, offset)
    return list(db.scalars(stmt).all())


def list_measurements(
    db: Session,
    experiment_id: uuid.UUID,
    user: User,
    *,
    client_id: uuid.UUID | None = None,
    update_id: uuid.UUID | None = None,
    limit: int | None = 100,
    offset: int = 0,
) -> list[MeasurementRecordRead]:
    require_experiment_owner(db, experiment_id, user)
    stmt = (
        select(Reception)
        .join(Update, Reception.update_id == Update.id)
        .join(Client, Update.client_id == Client.id)
        .where(
            Client.experiment_id == experiment_id,
            Reception.transmission_id.is_not(None),
        )
        .options(
            joinedload(Reception.update).joinedload(Update.decision),
            joinedload(Reception.transmission),
        )
        .order_by(Reception.reception_time)
    )
    if client_id is not None:
        stmt = stmt.where(Reception.client_id == client_id)
    if update_id is not None:
        stmt = stmt.where(Reception.update_id == update_id)
    stmt = _apply_pagination(stmt, limit, offset)

    records: list[MeasurementRecordRead] = []
    for reception in db.scalars(stmt).unique().all():
        transmission = reception.transmission
        if transmission is None:
            continue
        decision = reception.update.decision
        records.append(
            MeasurementRecordRead(
                update=UpdateRead.model_validate(reception.update),
                decision=(
                    DecisionRead.model_validate(decision)
                    if decision is not None
                    else None
                ),
                transmission=TransmissionRead.model_validate(transmission),
                reception=ReceptionRead.model_validate(reception),
            )
        )
    return records
