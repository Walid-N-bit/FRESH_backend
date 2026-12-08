from __future__ import annotations

from pydantic import BaseModel

from app.schemas.client import ClientRead
from app.schemas.decision import DecisionRead
from app.schemas.experiment import ExperimentRead
from app.schemas.measurement import ProbeObservationRead
from app.schemas.path import PathRead
from app.schemas.reception import ReceptionRead
from app.schemas.transmission import TransmissionRead
from app.schemas.update import UpdateRead


class ExperimentCounts(BaseModel):
    clients: int
    paths: int
    updates: int
    decisions: int
    transmissions: int
    receptions: int
    probe_observations: int


class ExperimentTotals(BaseModel):
    transmitted_payload_bytes: int
    received_payload_bytes: int


class ExperimentResults(BaseModel):
    experiment: ExperimentRead
    counts: ExperimentCounts
    totals: ExperimentTotals


class ExperimentEvents(BaseModel):
    updates: list[UpdateRead]
    decisions: list[DecisionRead]
    transmissions: list[TransmissionRead]
    receptions: list[ReceptionRead]
    probe_observations: list[ProbeObservationRead]


class ExperimentExport(BaseModel):
    """Raw experimental evidence; evaluation metrics are computed offline."""

    experiment: ExperimentRead
    clients: list[ClientRead]
    paths: list[PathRead]
    updates: list[UpdateRead]
    decisions: list[DecisionRead]
    transmissions: list[TransmissionRead]
    receptions: list[ReceptionRead]
    probe_observations: list[ProbeObservationRead]
