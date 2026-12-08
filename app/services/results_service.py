from __future__ import annotations

import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.dependencies.authentication import require_experiment_owner
from app.models.client import Client
from app.models.decision import Decision
from app.models.path import Path
from app.models.probe_observation import ProbeObservation
from app.models.reception import Reception
from app.models.transmission import Transmission
from app.models.update import Update
from app.models.user import User
from app.schemas.client import ClientRead
from app.schemas.decision import DecisionRead
from app.schemas.experiment import ExperimentRead
from app.schemas.measurement import ProbeObservationRead
from app.schemas.path import PathRead
from app.schemas.reception import ReceptionRead
from app.schemas.results import (
    ExperimentCounts,
    ExperimentEvents,
    ExperimentExport,
    ExperimentResults,
    ExperimentTotals,
)
from app.schemas.transmission import TransmissionRead
from app.schemas.update import UpdateRead
from app.services.measurement_service import (
    list_decisions,
    list_probes,
    list_receptions,
    list_transmissions,
    list_updates,
)


def _count(db: Session, stmt) -> int:
    return int(db.scalar(stmt) or 0)


def get_results(
    db: Session, experiment_id: uuid.UUID, user: User
) -> ExperimentResults:
    experiment = require_experiment_owner(db, experiment_id, user)

    clients = _count(
        db,
        select(func.count(Client.id)).where(Client.experiment_id == experiment_id),
    )
    paths = _count(
        db,
        select(func.count(Path.id))
        .join(Client, Path.client_id == Client.id)
        .where(Client.experiment_id == experiment_id),
    )
    updates = _count(
        db,
        select(func.count(Update.id))
        .join(Client, Update.client_id == Client.id)
        .where(Client.experiment_id == experiment_id),
    )
    decisions = _count(
        db,
        select(func.count(Decision.id))
        .join(Update, Decision.update_id == Update.id)
        .join(Client, Update.client_id == Client.id)
        .where(Client.experiment_id == experiment_id),
    )
    transmissions = _count(
        db,
        select(func.count(Transmission.id))
        .join(Update, Transmission.update_id == Update.id)
        .join(Client, Update.client_id == Client.id)
        .where(Client.experiment_id == experiment_id),
    )
    receptions = _count(
        db,
        select(func.count(Reception.id))
        .join(Update, Reception.update_id == Update.id)
        .join(Client, Update.client_id == Client.id)
        .where(Client.experiment_id == experiment_id),
    )
    probes = _count(
        db,
        select(func.count(ProbeObservation.id))
        .join(Client, ProbeObservation.client_id == Client.id)
        .where(Client.experiment_id == experiment_id),
    )

    transmitted_bytes = _count(
        db,
        select(func.coalesce(func.sum(Transmission.payload_size), 0))
        .join(Update, Transmission.update_id == Update.id)
        .join(Client, Update.client_id == Client.id)
        .where(Client.experiment_id == experiment_id),
    )
    received_bytes = _count(
        db,
        select(func.coalesce(func.sum(Reception.payload_size), 0))
        .join(Update, Reception.update_id == Update.id)
        .join(Client, Update.client_id == Client.id)
        .where(Client.experiment_id == experiment_id),
    )

    return ExperimentResults(
        experiment=ExperimentRead.model_validate(experiment),
        counts=ExperimentCounts(
            clients=clients,
            paths=paths,
            updates=updates,
            decisions=decisions,
            transmissions=transmissions,
            receptions=receptions,
            probe_observations=probes,
        ),
        totals=ExperimentTotals(
            transmitted_payload_bytes=transmitted_bytes,
            received_payload_bytes=received_bytes,
        ),
    )


def get_events(
    db: Session, experiment_id: uuid.UUID, user: User
) -> ExperimentEvents:
    return ExperimentEvents(
        updates=[
            UpdateRead.model_validate(item)
            for item in list_updates(db, experiment_id, user, limit=None)
        ],
        decisions=[
            DecisionRead.model_validate(item)
            for item in list_decisions(db, experiment_id, user, limit=None)
        ],
        transmissions=[
            TransmissionRead.model_validate(item)
            for item in list_transmissions(db, experiment_id, user, limit=None)
        ],
        receptions=[
            ReceptionRead.model_validate(item)
            for item in list_receptions(db, experiment_id, user, limit=None)
        ],
        probe_observations=[
            ProbeObservationRead.model_validate(item)
            for item in list_probes(db, experiment_id, user, limit=None)
        ],
    )


def export_experiment(
    db: Session, experiment_id: uuid.UUID, user: User
) -> ExperimentExport:
    experiment = require_experiment_owner(db, experiment_id, user)
    events = get_events(db, experiment_id, user)

    clients = list(
        db.scalars(
            select(Client)
            .where(Client.experiment_id == experiment_id)
            .order_by(Client.registered_at)
        ).all()
    )
    paths = list(
        db.scalars(
            select(Path)
            .join(Client, Path.client_id == Client.id)
            .where(Client.experiment_id == experiment_id)
            .order_by(Path.created_at)
        ).all()
    )

    return ExperimentExport(
        experiment=ExperimentRead.model_validate(experiment),
        clients=[ClientRead.model_validate(item) for item in clients],
        paths=[PathRead.model_validate(item) for item in paths],
        updates=events.updates,
        decisions=events.decisions,
        transmissions=events.transmissions,
        receptions=events.receptions,
        probe_observations=events.probe_observations,
    )
