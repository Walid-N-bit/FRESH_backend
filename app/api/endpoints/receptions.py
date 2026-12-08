from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.authentication import get_current_active_user
from app.models.reception import Reception
from app.models.user import User
from app.schemas.reception import ReceptionRead
from app.services import measurement_service

router = APIRouter(prefix="/receptions", tags=["Receptions"])


@router.get("", response_model=list[ReceptionRead])
def list_receptions(
    experiment_id: uuid.UUID = Query(...),
    client_id: uuid.UUID | None = Query(default=None),
    update_id: uuid.UUID | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> list[Reception]:
    return measurement_service.list_receptions(
        db,
        experiment_id,
        current_user,
        client_id=client_id,
        update_id=update_id,
        limit=limit,
        offset=offset,
    )
