from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.authentication import get_current_active_user, get_current_client
from app.models.client import Client
from app.models.decision import Decision
from app.models.user import User
from app.schemas.decision import DecisionCreate, DecisionRead
from app.services import event_service, measurement_service

router = APIRouter(prefix="/decisions", tags=["Decisions"])


@router.post("", response_model=DecisionRead, status_code=status.HTTP_201_CREATED)
def create_decision(
    payload: DecisionCreate,
    client: Client = Depends(get_current_client),
    db: Session = Depends(get_db),
) -> Decision:
    decision, _ = event_service.ingest_decision(db, client, payload)
    db.commit()
    return decision


@router.get("", response_model=list[DecisionRead])
def list_decisions(
    experiment_id: uuid.UUID = Query(...),
    client_id: uuid.UUID | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> list[Decision]:
    return measurement_service.list_decisions(
        db,
        experiment_id,
        current_user,
        client_id=client_id,
        limit=limit,
        offset=offset,
    )
