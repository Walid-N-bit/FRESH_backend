from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import AwareDatetime, BaseModel, Field, model_validator

from app.schemas.common import ORMModel
from app.schemas.decision import DecisionCreate, DecisionRead
from app.schemas.reception import ReceptionCreate, ReceptionRead
from app.schemas.transmission import (
    PathReference,
    TransmissionCreate,
    TransmissionRead,
)
from app.schemas.update import UpdateCreate, UpdateRead


class ProbeObservationCreate(PathReference):
    event_id: uuid.UUID
    probe_sequence: int = Field(ge=0)
    sent_at: AwareDatetime | None = None
    received_at: AwareDatetime | None = None
    rtt_ms: float | None = Field(default=None, ge=0.0)
    success: bool = False
    timeout: bool = False

    @model_validator(mode="after")
    def _validate_probe(self) -> ProbeObservationCreate:
        if self.success and self.rtt_ms is None:
            raise ValueError("successful probes must include rtt_ms")
        if self.success and self.timeout:
            raise ValueError("a probe cannot be both successful and timed out")
        return self


class ProbeObservationRead(ORMModel):
    id: uuid.UUID
    event_id: uuid.UUID
    client_id: uuid.UUID
    path_id: uuid.UUID
    probe_sequence: int
    sent_at: datetime | None
    received_at: datetime | None
    rtt_ms: float | None
    success: bool
    timeout: bool
    server_received_at: datetime


class MeasurementRecord(BaseModel):
    """Combined client-side and server-side observations for one transmission."""

    update: UpdateCreate
    decision: DecisionCreate | None = None
    transmission: TransmissionCreate
    reception: ReceptionCreate | None = None

    @model_validator(mode="after")
    def _validate_correlation(self) -> MeasurementRecord:
        if self.update.id is None:
            raise ValueError("update.id is required in a measurement record")
        if self.transmission.update_id != self.update.id:
            raise ValueError("transmission.update_id must match update.id")
        if self.reception is not None and self.reception.update_id != self.update.id:
            raise ValueError("reception.update_id must match update.id")
        if self.decision is not None and self.decision.update_id != self.update.id:
            raise ValueError("decision.update_id must match update.id")
        return self


class MeasurementRecordRead(BaseModel):
    update: UpdateRead
    decision: DecisionRead | None = None
    transmission: TransmissionRead
    reception: ReceptionRead | None = None


class BatchIngestionResult(BaseModel):
    records_received: int
    updates_created: int
    decisions_created: int
    transmissions_created: int
    receptions_created: int
    duplicates_skipped: int


class ProbeBatchResult(BaseModel):
    records_received: int
    created: int
    duplicates_skipped: int
