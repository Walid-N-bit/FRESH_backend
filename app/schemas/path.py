from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel


class PathCreate(BaseModel):
    path_identifier: str = Field(min_length=1, max_length=64)
    interface_name: str | None = Field(default=None, max_length=64)
    technology: str | None = Field(default=None, max_length=32)
    source_address: str | None = Field(default=None, max_length=64)


class PathUpdate(BaseModel):
    path_identifier: str | None = Field(default=None, min_length=1, max_length=64)
    interface_name: str | None = Field(default=None, max_length=64)
    technology: str | None = Field(default=None, max_length=32)
    source_address: str | None = Field(default=None, max_length=64)


class PathRead(ORMModel):
    id: uuid.UUID
    client_id: uuid.UUID
    path_identifier: str
    interface_name: str | None
    technology: str | None
    source_address: str | None
    created_at: datetime
