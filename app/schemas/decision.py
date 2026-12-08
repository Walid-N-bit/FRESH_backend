from __future__ import annotations

import uuid
from datetime import datetime
from typing import Literal

from pydantic import AwareDatetime, BaseModel, Field

from app.schemas.common import ORMModel

DecisionKind = Literal["SEND", "REPLICATE", "DROP"]


class DecisionCreate(BaseModel):
    update_id: uuid.UUID
    decision_time: AwareDatetime
    remaining_lifetime_ms: int
    best_path_id: uuid.UUID | None = None
    best_probability: float = Field(ge=0.0, le=1.0)
    selected_paths: list[str] = Field(default_factory=list)
    path_probabilities: dict[str, float] = Field(default_factory=dict)
    path_rtt_estimates: dict[str, float | None] = Field(default_factory=dict)
    candidate_gains: dict[str, float] = Field(default_factory=dict)
    history_sizes: dict[str, int] = Field(default_factory=dict)
    decision: DecisionKind


class DecisionRead(ORMModel):
    id: uuid.UUID
    update_id: uuid.UUID
    decision_time: datetime
    remaining_lifetime_ms: int
    best_path_id: uuid.UUID | None
    best_probability: float
    selected_paths: list
    path_probabilities: dict
    path_rtt_estimates: dict
    candidate_gains: dict
    history_sizes: dict
    decision: str
