from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import AwareDatetime, BaseModel, Field

from app.schemas.common import ORMModel


class ReceptionCreate(BaseModel):
    id: uuid.UUID | None = None
    event_id: uuid.UUID
    update_id: uuid.UUID
    transmission_id: uuid.UUID | None = None
    path_id: uuid.UUID | None = None
    path_identifier: str = Field(min_length=1, max_length=64)
    # Timestamp measured by the server when the application data arrived.
    reception_time: AwareDatetime
    payload_size: int = Field(ge=0)
    integrity_valid: bool | None = None


class ReceptionRead(ORMModel):
    id: uuid.UUID
    event_id: uuid.UUID
    update_id: uuid.UUID
    client_id: uuid.UUID
    transmission_id: uuid.UUID | None
    path_id: uuid.UUID | None
    path_identifier: str
    reception_time: datetime
    payload_size: int
    integrity_valid: bool | None
    server_received_at: datetime
