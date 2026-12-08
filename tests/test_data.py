from __future__ import annotations

import hashlib
import uuid
from datetime import datetime, timezone

from app.config import settings


def _data_params(update_id: str, transmission_id: str, checksum: str | None = None):
    params = {
        "update_id": update_id,
        "transmission_id": transmission_id,
        "path_identifier": "wifi",
    }
    if checksum is not None:
        params["checksum_sha256"] = checksum
    return params


def test_data_reception_measures_without_persisting(
    api, user, experiment, client_ctx
):
    payload = b"hello fresh"
    digest = hashlib.sha256(payload).hexdigest()
    update_id = str(uuid.uuid4())
    transmission_id = str(uuid.uuid4())

    response = api.post(
        "/data",
        params=_data_params(update_id, transmission_id, digest),
        content=payload,
        headers=client_ctx["headers"],
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["status"] == "received"
    assert body["update_id"] == update_id
    assert body["transmission_id"] == transmission_id
    assert body["path_identifier"] == "wifi"
    assert body["received_payload_size"] == len(payload)
    assert body["integrity_valid"] is True
    assert body["checksum_sha256"] == digest
    assert body["server_received_at"]

    # The application payload and the reception record are not persisted.
    response = api.get(
        "/receptions",
        params={"experiment_id": experiment["id"]},
        headers=user["headers"],
    )
    assert response.status_code == 200
    assert response.json() == []


def test_data_checksum_handling(api, client_ctx):
    payload = b"payload"
    good = hashlib.sha256(payload).hexdigest()
    bad = hashlib.sha256(b"other").hexdigest()

    response = api.post(
        "/data",
        params=_data_params(str(uuid.uuid4()), str(uuid.uuid4()), bad),
        content=payload,
        headers=client_ctx["headers"],
    )
    assert response.status_code == 200
    assert response.json()["integrity_valid"] is False

    response = api.post(
        "/data",
        params=_data_params(str(uuid.uuid4()), str(uuid.uuid4())),
        content=payload,
        headers=client_ctx["headers"],
    )
    assert response.status_code == 200
    assert response.json()["integrity_valid"] is None
    assert response.json()["checksum_sha256"] == good

    # Malformed checksums are rejected.
    response = api.post(
        "/data",
        params=_data_params(str(uuid.uuid4()), str(uuid.uuid4()), "not-a-checksum"),
        content=payload,
        headers=client_ctx["headers"],
    )
    assert response.status_code == 422


def test_data_enforces_payload_limit(api, client_ctx, monkeypatch):
    monkeypatch.setattr(settings, "MAX_PAYLOAD_BYTES", 4)

    response = api.post(
        "/data",
        params=_data_params(str(uuid.uuid4()), str(uuid.uuid4())),
        content=b"12345",
        headers=client_ctx["headers"],
    )
    assert response.status_code == 413


def test_data_requires_client_authentication(api):
    response = api.post(
        "/data",
        params=_data_params(str(uuid.uuid4()), str(uuid.uuid4())),
        content=b"x",
    )
    assert response.status_code == 401


def test_data_requires_metadata(api, client_ctx):
    response = api.post(
        "/data", content=b"x", headers=client_ctx["headers"]
    )
    assert response.status_code == 422


def test_data_path_does_not_enforce_persistence_ownership(
    api, experiment, client_ctx
):
    now = datetime.now(timezone.utc).isoformat()
    response = api.post(
        "/updates",
        json={
            "update_sequence": 1,
            "generation_time": now,
            "payload_size": 10,
            "deadline_ms": 100,
        },
        headers=client_ctx["headers"],
    )
    assert response.status_code == 201
    update_id = response.json()["id"]

    response = api.post(
        "/clients/register",
        json={"experiment_id": experiment["id"], "client_name": "laptop-2"},
    )
    second_headers = {"Authorization": f"Bearer {response.json()['client_token']}"}

    # The transmission path only measures; it does not consult the database.
    response = api.post(
        "/data",
        params=_data_params(update_id, str(uuid.uuid4())),
        content=b"x",
        headers=second_headers,
    )
    assert response.status_code == 200

    # Ownership is enforced when the combined record is persisted.
    record = {
        "update": {
            "id": update_id,
            "update_sequence": 1,
            "generation_time": now,
            "payload_size": 10,
            "deadline_ms": 100,
        },
        "transmission": {
            "event_id": str(uuid.uuid4()),
            "update_id": update_id,
            "path_identifier": "wifi",
            "transmission_time": now,
            "payload_size": 10,
        },
        "reception": {
            "event_id": str(uuid.uuid4()),
            "update_id": update_id,
            "path_identifier": "wifi",
            "reception_time": now,
            "payload_size": 10,
        },
    }
    response = api.post(
        "/measurements/batch", json=[record], headers=second_headers
    )
    assert response.status_code == 409
