from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import AwareDatetime, BaseModel, Field

from app.schemas.common import ORMModel


class UpdateCreate(BaseModel):
    # Optional: clients may let the backend generate the update id.
    id: uuid.UUID | None = None
    update_sequence: int = Field(ge=0)
    generation_time: AwareDatetime
    payload_size: int = Field(gt=0)
    deadline_ms: int = Field(ge=0)
    # Optional clock-offset estimate and uncertainty for one-way delay analysis.
    clock_offset_ms: float | None = None
    clock_uncertainty_ms: float | None = Field(default=None, ge=0.0)


class UpdateRead(ORMModel):
    id: uuid.UUID
    client_id: uuid.UUID
    update_sequence: int
    generation_time: datetime
    payload_size: int
    deadline_ms: int
    clock_offset_ms: float | None
    clock_uncertainty_ms: float | None
    created_at: datetime
