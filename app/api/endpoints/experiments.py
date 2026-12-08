from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.authentication import get_current_active_user
from app.models.experiment import Experiment
from app.models.user import User
from app.schemas.experiment import (
    ExperimentCreate,
    ExperimentRead,
    ExperimentStatusRead,
    ExperimentUpdate,
)
from app.services import experiment_service

router = APIRouter(prefix="/experiments", tags=["Experiments"])


@router.post("", response_model=ExperimentRead, status_code=status.HTTP_201_CREATED)
def create_experiment(
    payload: ExperimentCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Experiment:
    experiment = experiment_service.create_experiment(db, current_user, payload)
    db.commit()
    return experiment


@router.get("", response_model=list[ExperimentRead])
def list_experiments(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> list[Experiment]:
    return experiment_service.list_experiments(db, current_user)


@router.get("/{experiment_id}", response_model=ExperimentRead)
def get_experiment(
    experiment_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Experiment:
    return experiment_service.get_experiment(db, experiment_id, current_user)


@router.patch("/{experiment_id}", response_model=ExperimentRead)
def update_experiment(
    experiment_id: uuid.UUID,
    payload: ExperimentUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Experiment:
    experiment = experiment_service.get_experiment(db, experiment_id, current_user)
    experiment = experiment_service.update_experiment(db, experiment, payload)
    db.commit()
    return experiment


@router.post("/{experiment_id}/start", response_model=ExperimentRead)
def start_experiment(
    experiment_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Experiment:
    experiment = experiment_service.get_experiment(db, experiment_id, current_user)
    experiment = experiment_service.start_experiment(db, experiment)
    db.commit()
    return experiment


@router.post("/{experiment_id}/stop", response_model=ExperimentRead)
def stop_experiment(
    experiment_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Experiment:
    experiment = experiment_service.get_experiment(db, experiment_id, current_user)
    experiment = experiment_service.stop_experiment(db, experiment)
    db.commit()
    return experiment


@router.post("/{experiment_id}/abort", response_model=ExperimentRead)
def abort_experiment(
    experiment_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Experiment:
    experiment = experiment_service.get_experiment(db, experiment_id, current_user)
    experiment = experiment_service.abort_experiment(db, experiment)
    db.commit()
    return experiment


@router.get("/{experiment_id}/status", response_model=ExperimentStatusRead)
def get_experiment_status(
    experiment_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Experiment:
    return experiment_service.get_experiment(db, experiment_id, current_user)
