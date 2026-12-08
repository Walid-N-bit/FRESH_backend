from __future__ import annotations

import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.client import Client
from app.models.decision import Decision
from app.models.path import Path
from app.models.probe_observation import ProbeObservation
from app.models.reception import Reception
from app.models.transmission import Transmission
from app.models.update import Update
from app.schemas.decision import DecisionCreate
from app.schemas.measurement import (
    BatchIngestionResult,
    MeasurementRecord,
    ProbeObservationCreate,
)
from app.schemas.reception import ReceptionCreate
from app.schemas.transmission import TransmissionCreate
from app.schemas.update import UpdateCreate
from app.services.path_service import get_owned_path, resolve_path
from app.services.reception_service import persist_reception


def _get_client_update(db: Session, client: Client, update_id: uuid.UUID) -> Update:
    update = db.get(Update, update_id)
    if update is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Update not found"
        )
    if update.client_id != client.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Update does not belong to the authenticated client",
        )
    return update


def ingest_update(
    db: Session, client: Client, payload: UpdateCreate
) -> tuple[Update, bool]:
    if payload.id is not None:
        existing = db.get(Update, payload.id)
        if existing is not None:
            if existing.client_id != client.id:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Update id belongs to another client",
                )
            return existing, False

    existing_sequence = db.scalar(
        select(Update).where(
            Update.client_id == client.id,
            Update.update_sequence == payload.update_sequence,
        )
    )
    if existing_sequence is not None:
        if payload.id is not None and existing_sequence.id != payload.id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Update sequence already exists with a different update id",
            )
        return existing_sequence, False

    kwargs: dict = {
        "client_id": client.id,
        "update_sequence": payload.update_sequence,
        "generation_time": payload.generation_time,
        "payload_size": payload.payload_size,
        "deadline_ms": payload.deadline_ms,
        "clock_offset_ms": payload.clock_offset_ms,
        "clock_uncertainty_ms": payload.clock_uncertainty_ms,
    }
    if payload.id is not None:
        kwargs["id"] = payload.id

    update = Update(**kwargs)
    db.add(update)
    db.flush()
    return update, True


def ingest_decision(
    db: Session, client: Client, payload: DecisionCreate
) -> tuple[Decision, bool]:
    update = _get_client_update(db, client, payload.update_id)

    existing = db.scalar(
        select(Decision).where(Decision.update_id == update.id)
    )
    if existing is not None:
        return existing, False

    if payload.best_path_id is not None:
        get_owned_path(db, payload.best_path_id, client)

    decision = Decision(
        update_id=update.id,
        decision_time=payload.decision_time,
        remaining_lifetime_ms=payload.remaining_lifetime_ms,
        best_path_id=payload.best_path_id,
        best_probability=payload.best_probability,
        selected_paths=payload.selected_paths,
        path_probabilities=payload.path_probabilities,
        path_rtt_estimates=payload.path_rtt_estimates,
        candidate_gains=payload.candidate_gains,
        history_sizes=payload.history_sizes,
        decision=payload.decision,
    )
    db.add(decision)
    db.flush()
    return decision, True


def ingest_transmission(
    db: Session, client: Client, payload: TransmissionCreate
) -> tuple[Transmission, bool]:
    update = _get_client_update(db, client, payload.update_id)

    existing = db.scalar(
        select(Transmission).where(Transmission.event_id == payload.event_id)
    )
    if existing is not None:
        if existing.update_id != update.id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Transmission event id is already associated with another update",
            )
        return existing, False

    if payload.id is not None:
        existing_id = db.get(Transmission, payload.id)
        if existing_id is not None:
            if (
                existing_id.event_id != payload.event_id
                or existing_id.update_id != update.id
            ):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Transmission id is already associated with another event",
                )
            return existing_id, False

    path: Path | None = resolve_path(
        db, client, payload.path_id, payload.path_identifier
    )
    if path is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=(
                f"Path '{payload.path_identifier}' is not registered for the client"
            ),
        )
    path_identifier = path.path_identifier

    kwargs: dict = {
        "event_id": payload.event_id,
        "update_id": update.id,
        "path_id": path.id if path is not None else None,
        "path_identifier": path_identifier,
        "transmission_time": payload.transmission_time,
        "payload_size": payload.payload_size,
        "status": payload.status,
    }
    if payload.id is not None:
        kwargs["id"] = payload.id

    transmission = Transmission(**kwargs)
    db.add(transmission)
    db.flush()
    return transmission, True


def ingest_reception(
    db: Session, client: Client, payload: ReceptionCreate
) -> tuple[Reception, bool]:
    return persist_reception(db, client, payload)


def ingest_probes(
    db: Session, client: Client, observations: list[ProbeObservationCreate]
) -> dict[str, int]:
    created = 0
    duplicates = 0

    for payload in observations:
        path = resolve_path(db, client, payload.path_id, payload.path_identifier)
        if path is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=(
                    f"Path '{payload.path_identifier}' is not registered for the client"
                ),
            )

        existing = db.scalar(
            select(ProbeObservation).where(
                ProbeObservation.event_id == payload.event_id
            )
        )
        if existing is not None:
            if (
                existing.client_id != client.id
                or existing.path_id != path.id
                or existing.probe_sequence != payload.probe_sequence
            ):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Probe event id is already associated with another event",
                )
            duplicates += 1
            continue

        db.add(
            ProbeObservation(
                event_id=payload.event_id,
                client_id=client.id,
                path_id=path.id,
                probe_sequence=payload.probe_sequence,
                sent_at=payload.sent_at,
                received_at=payload.received_at,
                rtt_ms=payload.rtt_ms,
                success=payload.success,
                timeout=payload.timeout,
            )
        )
        created += 1

    db.flush()
    return {"created": created, "duplicates": duplicates}


def ingest_measurement_batch(
    db: Session, client: Client, records: list[MeasurementRecord]
) -> BatchIngestionResult:
    """Persist combined client/server measurement records atomically.

    The caller commits the transaction; any validation failure aborts the
    whole batch.
    """
    updates_created = 0
    decisions_created = 0
    transmissions_created = 0
    receptions_created = 0
    duplicates = 0

    for record in records:
        if record.update.id is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="update.id is required in a measurement record",
            )

        update, created = ingest_update(db, client, record.update)
        updates_created += int(created)
        duplicates += int(not created)

        if record.decision is not None:
            if record.decision.update_id != update.id:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                    detail="Decision update_id does not match the record update",
                )
            _, created = ingest_decision(db, client, record.decision)
            decisions_created += int(created)
            duplicates += int(not created)

        if record.transmission.update_id != update.id:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Transmission update_id does not match the record update",
            )
        transmission, created = ingest_transmission(db, client, record.transmission)
        transmissions_created += int(created)
        duplicates += int(not created)

        if record.reception is not None:
            reception_payload = record.reception
            if reception_payload.update_id != update.id:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                    detail="Reception update_id does not match the record update",
                )
            if reception_payload.transmission_id is None:
                reception_payload = reception_payload.model_copy(
                    update={"transmission_id": transmission.id}
                )
            elif reception_payload.transmission_id != transmission.id:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                    detail=(
                        "Reception transmission_id does not match the record "
                        "transmission"
                    ),
                )

            _, created = ingest_reception(db, client, reception_payload)
            receptions_created += int(created)
            duplicates += int(not created)

    return BatchIngestionResult(
        records_received=len(records),
        updates_created=updates_created,
        decisions_created=decisions_created,
        transmissions_created=transmissions_created,
        receptions_created=receptions_created,
        duplicates_skipped=duplicates,
    )
