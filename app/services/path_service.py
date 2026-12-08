from __future__ import annotations

import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.dependencies.authentication import require_client_owner
from app.models.client import Client
from app.models.path import Path
from app.models.user import User
from app.schemas.path import PathCreate, PathUpdate
from app.utils.validation import validate_path_identifier


def _duplicate_identifier(
    db: Session, client_id: uuid.UUID, path_identifier: str, exclude_id: uuid.UUID | None = None
) -> bool:
    stmt = select(Path).where(
        Path.client_id == client_id, Path.path_identifier == path_identifier
    )
    if exclude_id is not None:
        stmt = stmt.where(Path.id != exclude_id)
    return db.scalar(stmt) is not None


def create_path(db: Session, client: Client, payload: PathCreate) -> Path:
    identifier = validate_path_identifier(payload.path_identifier)
    if _duplicate_identifier(db, client.id, identifier):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A path with this identifier is already registered for the client",
        )

    path = Path(
        client_id=client.id,
        path_identifier=identifier,
        interface_name=payload.interface_name,
        technology=payload.technology,
        source_address=payload.source_address,
    )
    db.add(path)
    db.flush()
    return path


def list_paths(db: Session, client_id: uuid.UUID, user: User) -> list[Path]:
    require_client_owner(db, client_id, user)
    return list(
        db.scalars(
            select(Path).where(Path.client_id == client_id).order_by(Path.created_at)
        ).all()
    )


def get_owned_path(db: Session, path_id: uuid.UUID, client: Client) -> Path:
    path = db.get(Path, path_id)
    if path is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Path not found")
    if path.client_id != client.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Path does not belong to the authenticated client",
        )
    return path


def update_path(db: Session, path: Path, payload: PathUpdate) -> Path:
    if payload.path_identifier is not None:
        identifier = validate_path_identifier(payload.path_identifier)
        if _duplicate_identifier(db, path.client_id, identifier, exclude_id=path.id):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A path with this identifier is already registered for the client",
            )
        path.path_identifier = identifier

    if payload.interface_name is not None:
        path.interface_name = payload.interface_name
    if payload.technology is not None:
        path.technology = payload.technology
    if payload.source_address is not None:
        path.source_address = payload.source_address

    db.flush()
    return path


def delete_path(db: Session, path: Path) -> None:
    db.delete(path)
    db.flush()


def resolve_path(
    db: Session,
    client: Client,
    path_id: uuid.UUID | None,
    path_identifier: str | None,
) -> Path | None:
    """Resolve a path reference to a registered path owned by the client."""
    if path_id is not None:
        path = get_owned_path(db, path_id, client)
        if (
            path_identifier is not None
            and path.path_identifier != path_identifier
        ):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="path_id and path_identifier refer to different paths",
            )
        return path

    if path_identifier:
        return db.scalar(
            select(Path).where(
                Path.client_id == client.id,
                Path.path_identifier == path_identifier,
            )
        )
    return None
