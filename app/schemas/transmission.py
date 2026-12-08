from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import AwareDatetime, BaseModel, Field, model_validator

from app.schemas.common import ORMModel


class PathReference(BaseModel):
    """A path may be referenced by database id or by client path identifier."""

    path_id: uuid.UUID | None = None
    path_identifier: str | None = Field(default=None, min_length=1, max_length=64)

    @model_validator(mode="after")
    def _require_path_reference(self) -> PathReference:
        if self.path_id is None and not self.path_identifier:
            raise ValueError("path_id or path_identifier is required")
        return self


class TransmissionCreate(PathReference):
    id: uuid.UUID | None = None
    event_id: uuid.UUID
    update_id: uuid.UUID
    transmission_time: AwareDatetime
    payload_size: int = Field(gt=0)
    status: str | None = Field(default=None, max_length=32)


class TransmissionRead(ORMModel):
    id: uuid.UUID
    event_id: uuid.UUID
    update_id: uuid.UUID
    path_id: uuid.UUID | None
    path_identifier: str | None
    transmission_time: datetime
    payload_size: int
    status: str | None
    server_received_at: datetime
