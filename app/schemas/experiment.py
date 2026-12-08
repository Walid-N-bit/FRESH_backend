from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel


class ExperimentCreate(BaseModel):
    name: str = Field(min_length=1, max_length=128)
    description: str | None = Field(default=None, max_length=4096)
    configuration: dict[str, Any] = Field(default_factory=dict)
    algorithm_version: str | None = Field(default=None, max_length=64)


class ExperimentUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=128)
    description: str | None = Field(default=None, max_length=4096)
    configuration: dict[str, Any] | None = None
    algorithm_version: str | None = Field(default=None, max_length=64)


class ExperimentRead(ORMModel):
    id: uuid.UUID
    user_id: uuid.UUID
    name: str
    description: str | None
    status: str
    configuration: dict[str, Any]
    algorithm_version: str | None
    started_at: datetime | None
    ended_at: datetime | None
    created_at: datetime


class ExperimentStatusRead(ORMModel):
    id: uuid.UUID
    status: str
    started_at: datetime | None
    ended_at: datetime | None
