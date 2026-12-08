"""Authentication and ownership dependencies."""

from __future__ import annotations

import uuid

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import (
    HTTPAuthorizationCredentials,
    HTTPBearer,
    OAuth2PasswordBearer,
)
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import _401_HEADER
from app.database.session import get_db
from app.models.client import Client
from app.models.experiment import Experiment
from app.models.user import User
from app.utils.security import decode_access_token, hash_client_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/users/login")
client_scheme = HTTPBearer(auto_error=False)

_UNAUTHORIZED = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Could not validate credentials",
    headers=_401_HEADER,
)


def get_current_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
) -> User:
    try:
        payload = decode_access_token(token)
    except jwt.exceptions.InvalidTokenError:
        raise _UNAUTHORIZED from None

    subject = payload.get("sub")
    if not subject:
        raise _UNAUTHORIZED

    user: User | None = None
    try:
        user = db.get(User, uuid.UUID(subject))
    except (ValueError, TypeError):
        # Backwards compatibility with tokens whose subject is a username.
        user = db.scalar(select(User).where(User.username == subject))

    if user is None:
        raise _UNAUTHORIZED
    return user


def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Account disabled"
        )
    return current_user


def get_current_client(
    credentials: HTTPAuthorizationCredentials | None = Depends(client_scheme),
    db: Session = Depends(get_db),
) -> Client:
    if credentials is None or not credentials.credentials:
        raise _UNAUTHORIZED

    token_hash = hash_client_token(credentials.credentials)
    client = db.scalar(select(Client).where(Client.client_token_hash == token_hash))
    if client is None:
        raise _UNAUTHORIZED
    return client


def require_experiment_owner(
    db: Session, experiment_id: uuid.UUID, user: User
) -> Experiment:
    experiment = db.get(Experiment, experiment_id)
    if experiment is None or experiment.user_id != user.id:
        # 404 avoids leaking the existence of other users' experiments.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Experiment not found"
        )
    return experiment


def require_client_owner(db: Session, client_id: uuid.UUID, user: User) -> Client:
    client = db.get(Client, client_id)
    if client is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Client not found"
        )
    require_experiment_owner(db, client.experiment_id, user)
    return client
