from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.authentication import get_current_active_user
from app.models.user import User
from app.schemas.results import ExperimentEvents, ExperimentExport, ExperimentResults
from app.services import results_service

router = APIRouter(prefix="/experiments", tags=["Results"])


@router.get("/{experiment_id}/results", response_model=ExperimentResults)
def get_experiment_results(
    experiment_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> ExperimentResults:
    return results_service.get_results(db, experiment_id, current_user)


@router.get("/{experiment_id}/events", response_model=ExperimentEvents)
def get_experiment_events(
    experiment_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> ExperimentEvents:
    return results_service.get_events(db, experiment_id, current_user)


@router.get("/{experiment_id}/export", response_model=ExperimentExport)
def export_experiment(
    experiment_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> ExperimentExport:
    return results_service.export_experiment(db, experiment_id, current_user)
