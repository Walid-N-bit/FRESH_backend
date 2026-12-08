from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.authentication import get_current_active_user, get_current_client
from app.models.client import Client
from app.models.user import User
from app.schemas.measurement import (
    BatchIngestionResult,
    MeasurementRecord,
    MeasurementRecordRead,
    ProbeBatchResult,
    ProbeObservationCreate,
    ProbeObservationRead,
)
from app.services import event_service, measurement_service

router = APIRouter(prefix="/measurements", tags=["Measurements"])


@router.post(
    "/batch", response_model=BatchIngestionResult, status_code=status.HTTP_201_CREATED
)
def ingest_measurement_batch(
    records: list[MeasurementRecord],
    client: Client = Depends(get_current_client),
    db: Session = Depends(get_db),
) -> BatchIngestionResult:
    result = event_service.ingest_measurement_batch(db, client, records)
    db.commit()
    return result


@router.post(
    "/probes/batch",
    response_model=ProbeBatchResult,
    status_code=status.HTTP_201_CREATED,
)
def ingest_probe_batch(
    observations: list[ProbeObservationCreate],
    client: Client = Depends(get_current_client),
    db: Session = Depends(get_db),
) -> ProbeBatchResult:
    result = event_service.ingest_probes(db, client, observations)
    db.commit()
    return ProbeBatchResult(
        records_received=len(observations),
        created=result["created"],
        duplicates_skipped=result["duplicates"],
    )


@router.get("", response_model=list[MeasurementRecordRead])
def list_measurements(
    experiment_id: uuid.UUID = Query(...),
    client_id: uuid.UUID | None = Query(default=None),
    update_id: uuid.UUID | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> list[MeasurementRecordRead]:
    return measurement_service.list_measurements(
        db,
        experiment_id,
        current_user,
        client_id=client_id,
        update_id=update_id,
        limit=limit,
        offset=offset,
    )


@router.get("/probes", response_model=list[ProbeObservationRead])
def list_probes(
    experiment_id: uuid.UUID = Query(...),
    client_id: uuid.UUID | None = Query(default=None),
    path_id: uuid.UUID | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> list[ProbeObservationRead]:
    probes = measurement_service.list_probes(
        db,
        experiment_id,
        current_user,
        client_id=client_id,
        path_id=path_id,
        limit=limit,
        offset=offset,
    )
    return [ProbeObservationRead.model_validate(item) for item in probes]
