from __future__ import annotations

import uuid
from datetime import datetime, timezone


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def probe(event_id: str, path_identifier: str, sequence: int, success: bool, rtt):
    body = {
        "event_id": event_id,
        "path_identifier": path_identifier,
        "probe_sequence": sequence,
        "sent_at": now_iso(),
        "success": success,
        "timeout": not success,
    }
    if rtt is not None:
        body["rtt_ms"] = rtt
        body["received_at"] = now_iso()
    return body


def measurement_record(path_id: str, sequence: int = 1) -> dict:
    update_id = str(uuid.uuid4())
    transmission_id = str(uuid.uuid4())
    timestamp = now_iso()
    return {
        "update": {
            "id": update_id,
            "update_sequence": sequence,
            "generation_time": timestamp,
            "payload_size": 1024,
            "deadline_ms": 500,
            "clock_offset_ms": -12.4,
            "clock_uncertainty_ms": 1.8,
        },
        "decision": {
            "update_id": update_id,
            "decision_time": timestamp,
            "remaining_lifetime_ms": 450,
            "best_path_id": path_id,
            "best_probability": 0.9,
            "selected_paths": [path_id],
            "path_probabilities": {path_id: 0.9},
            "path_rtt_estimates": {path_id: 12.5},
            "candidate_gains": {path_id: 0.9},
            "history_sizes": {path_id: 10},
            "decision": "SEND",
        },
        "transmission": {
            "id": transmission_id,
            "event_id": str(uuid.uuid4()),
            "update_id": update_id,
            "path_id": path_id,
            "transmission_time": timestamp,
            "payload_size": 1024,
            "status": "sent",
        },
        "reception": {
            "event_id": str(uuid.uuid4()),
            "update_id": update_id,
            "path_identifier": "wifi",
            "reception_time": timestamp,
            "payload_size": 1024,
            "integrity_valid": True,
        },
    }
