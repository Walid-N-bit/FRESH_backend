from __future__ import annotations

import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.dependencies.authentication import require_experiment_owner
from app.models.experiment import Experiment, ExperimentStatus
from app.models.user import User
from app.schemas.experiment import ExperimentCreate, ExperimentUpdate
from app.utils.timestamps import utcnow


def create_experiment(db: Session, user: User, payload: ExperimentCreate) -> Experiment:
    experiment = Experiment(
        user_id=user.id,
        name=payload.name,
        description=payload.description,
        status=ExperimentStatus.CREATED,
        configuration=payload.configuration,
        algorithm_version=payload.algorithm_version,
    )
    db.add(experiment)
    db.flush()
    return experiment


def list_experiments(db: Session, user: User) -> list[Experiment]:
    return list(
        db.scalars(
            select(Experiment)
            .where(Experiment.user_id == user.id)
            .order_by(Experiment.created_at.desc())
        ).all()
    )


def get_experiment(db: Session, experiment_id: uuid.UUID, user: User) -> Experiment:
    return require_experiment_owner(db, experiment_id, user)


def update_experiment(
    db: Session, experiment: Experiment, payload: ExperimentUpdate
) -> Experiment:
    if payload.name is not None:
        experiment.name = payload.name
    if payload.description is not None:
        experiment.description = payload.description
    if payload.configuration is not None:
        experiment.configuration = payload.configuration
    if payload.algorithm_version is not None:
        experiment.algorithm_version = payload.algorithm_version
    db.flush()
    return experiment


def start_experiment(db: Session, experiment: Experiment) -> Experiment:
    if experiment.status != ExperimentStatus.CREATED:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Cannot start an experiment in status '{experiment.status}'",
        )
    experiment.status = ExperimentStatus.RUNNING
    experiment.started_at = utcnow()
    experiment.ended_at = None
    db.flush()
    return experiment


def stop_experiment(db: Session, experiment: Experiment) -> Experiment:
    if experiment.status != ExperimentStatus.RUNNING:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Cannot stop an experiment in status '{experiment.status}'",
        )
    experiment.status = ExperimentStatus.STOPPED
    experiment.ended_at = utcnow()
    db.flush()
    return experiment


def abort_experiment(db: Session, experiment: Experiment) -> Experiment:
    if experiment.status in {ExperimentStatus.STOPPED, ExperimentStatus.ABORTED}:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Cannot abort an experiment in status '{experiment.status}'",
        )
    experiment.status = ExperimentStatus.ABORTED
    experiment.ended_at = utcnow()
    db.flush()
    return experiment
