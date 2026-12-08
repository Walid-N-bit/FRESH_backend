from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.authentication import get_current_client
from app.models.client import Client
from app.models.path import Path
from app.schemas.path import PathCreate, PathRead, PathUpdate
from app.services import path_service

router = APIRouter(prefix="/paths", tags=["Paths"])


@router.post("", response_model=PathRead, status_code=status.HTTP_201_CREATED)
def create_path(
    payload: PathCreate,
    client: Client = Depends(get_current_client),
    db: Session = Depends(get_db),
) -> Path:
    path = path_service.create_path(db, client, payload)
    db.commit()
    return path


@router.patch("/{path_id}", response_model=PathRead)
def update_path(
    path_id: uuid.UUID,
    payload: PathUpdate,
    client: Client = Depends(get_current_client),
    db: Session = Depends(get_db),
) -> Path:
    path = path_service.get_owned_path(db, path_id, client)
    path = path_service.update_path(db, path, payload)
    db.commit()
    return path


@router.delete("/{path_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_path(
    path_id: uuid.UUID,
    client: Client = Depends(get_current_client),
    db: Session = Depends(get_db),
) -> Response:
    path = path_service.get_owned_path(db, path_id, client)
    path_service.delete_path(db, path)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
