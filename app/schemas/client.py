from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel


class ClientRegister(BaseModel):
    experiment_id: uuid.UUID
    client_name: str = Field(min_length=1, max_length=128)
    os_name: str | None = Field(default=None, max_length=64)
    os_version: str | None = Field(default=None, max_length=64)
    client_version: str | None = Field(default=None, max_length=64)


class ClientUpdate(BaseModel):
    client_name: str | None = Field(default=None, min_length=1, max_length=128)
    os_name: str | None = Field(default=None, max_length=64)
    os_version: str | None = Field(default=None, max_length=64)
    client_version: str | None = Field(default=None, max_length=64)


class ClientRead(ORMModel):
    id: uuid.UUID
    experiment_id: uuid.UUID
    client_name: str
    os_name: str | None
    os_version: str | None
    client_version: str | None
    registered_at: datetime


class ClientRegistered(BaseModel):
    client: ClientRead
    # Returned exactly once at registration time. Only its hash is stored.
    client_token: str
