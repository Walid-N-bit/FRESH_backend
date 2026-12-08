from __future__ import annotations

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class DataReceptionResponse(BaseModel):
    status: Literal["received"] = "received"
    update_id: uuid.UUID
    transmission_id: uuid.UUID
    path_identifier: str
    server_received_at: datetime
    received_payload_size: int
    integrity_valid: bool | None = None
    checksum_sha256: str | None = None
