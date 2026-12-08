from __future__ import annotations

import uuid

from tests.helpers import measurement_record, now_iso, probe


def test_probe_batch_is_idempotent_and_keeps_failures(api, user, experiment, client_ctx, path_ctx):
    observations = [
        probe(str(uuid.uuid4()), "wifi", 0, True, 11.5),
        probe(str(uuid.uuid4()), "wifi", 1, False, None),
    ]

    response = api.post(
        "/measurements/probes/batch",
        json=observations,
        headers=client_ctx["headers"],
    )
    assert response.status_code == 201, response.text
    assert response.json() == {
        "records_received": 2,
        "created": 2,
        "duplicates_skipped": 0,
    }

    response = api.post(
        "/measurements/probes/batch",
        json=observations,
        headers=client_ctx["headers"],
    )
    assert response.status_code == 201
    assert response.json()["created"] == 0
    assert response.json()["duplicates_skipped"] == 2

    response = api.get(
        "/measurements/probes",
        params={"experiment_id": experiment["id"]},
        headers=user["headers"],
    )
    assert response.status_code == 200
    probes = response.json()
    assert len(probes) == 2
    failed = [item for item in probes if not item["success"]]
    assert len(failed) == 1
    assert failed[0]["rtt_ms"] is None


def test_probe_validation(api, client_ctx, path_ctx):
    # Successful probes must carry an RTT.
    response = api.post(
        "/measurements/probes/batch",
        json=[probe(str(uuid.uuid4()), "wifi", 0, True, None)],
        headers=client_ctx["headers"],
    )
    assert response.status_code == 422

    # The path must be registered for the authenticated client.
    response = api.post(
        "/measurements/probes/batch",
        json=[probe(str(uuid.uuid4()), "unknown", 0, True, 5.0)],
        headers=client_ctx["headers"],
    )
    assert response.status_code == 404


def test_separate_event_endpoints(api, user, experiment, client_ctx, path_ctx):
    timestamp = now_iso()

    response = api.post(
        "/updates",
        json={
            "update_sequence": 1,
            "generation_time": timestamp,
            "payload_size": 100,
            "deadline_ms": 200,
        },
        headers=client_ctx["headers"],
    )
    assert response.status_code == 201
    update_id = response.json()["id"]

    response = api.post(
        "/updates/batch",
        json=[
            {
                "update_sequence": 2,
                "generation_time": timestamp,
                "payload_size": 200,
                "deadline_ms": 300,
            },
            {
                "update_sequence": 3,
                "generation_time": timestamp,
                "payload_size": 300,
                "deadline_ms": 400,
            },
        ],
        headers=client_ctx["headers"],
    )
    assert response.status_code == 201
    assert len(response.json()) == 2

    response = api.get(
        "/updates",
        params={"experiment_id": experiment["id"]},
        headers=user["headers"],
    )
    assert response.status_code == 200
    assert len(response.json()) == 3

    response = api.post(
        "/decisions",
        json={
            "update_id": update_id,
            "decision_time": timestamp,
            "remaining_lifetime_ms": 150,
            "best_path_id": path_ctx["id"],
            "best_probability": 0.8,
            "selected_paths": [path_ctx["id"]],
            "path_probabilities": {path_ctx["id"]: 0.8},
            "path_rtt_estimates": {path_ctx["id"]: 20.0},
            "candidate_gains": {},
            "history_sizes": {path_ctx["id"]: 5},
            "decision": "SEND",
        },
        headers=client_ctx["headers"],
    )
    assert response.status_code == 201

    response = api.get(
        "/decisions",
        params={"experiment_id": experiment["id"]},
        headers=user["headers"],
    )
    assert response.status_code == 200
    assert len(response.json()) == 1

    response = api.post(
        "/transmissions",
        json={
            "event_id": str(uuid.uuid4()),
            "update_id": update_id,
            "path_id": path_ctx["id"],
            "transmission_time": timestamp,
            "payload_size": 100,
            "status": "sent",
        },
        headers=client_ctx["headers"],
    )
    assert response.status_code == 201
    transmission_id = response.json()["id"]

    response = api.post(
        "/transmissions/batch",
        json=[
            {
                "event_id": str(uuid.uuid4()),
                "update_id": update_id,
                "path_id": path_ctx["id"],
                "transmission_time": timestamp,
                "payload_size": 100,
                "status": "sent",
            }
        ],
        headers=client_ctx["headers"],
    )
    assert response.status_code == 201

    response = api.get(
        "/transmissions",
        params={"experiment_id": experiment["id"]},
        headers=user["headers"],
    )
    assert response.status_code == 200
    assert len(response.json()) == 2

    # Receptions are only persisted through the combined measurement upload.
    response = api.get(
        "/receptions",
        params={"experiment_id": experiment["id"]},
        headers=user["headers"],
    )
    assert response.status_code == 200
    assert response.json() == []

    # Decisions for unknown updates are rejected.
    response = api.post(
        "/decisions",
        json={
            "update_id": str(uuid.uuid4()),
            "decision_time": timestamp,
            "remaining_lifetime_ms": 1,
            "best_probability": 0.5,
            "decision": "DROP",
        },
        headers=client_ctx["headers"],
    )
    assert response.status_code == 404

    assert transmission_id


def test_measurement_batch_round_trip_and_idempotency(
    api, user, experiment, client_ctx, path_ctx
):
    record = measurement_record(path_ctx["id"])

    response = api.post(
        "/measurements/batch", json=[record], headers=client_ctx["headers"]
    )
    assert response.status_code == 201, response.text
    assert response.json() == {
        "records_received": 1,
        "updates_created": 1,
        "decisions_created": 1,
        "transmissions_created": 1,
        "receptions_created": 1,
        "duplicates_skipped": 0,
    }

    # Retrying the same upload is idempotent.
    response = api.post(
        "/measurements/batch", json=[record], headers=client_ctx["headers"]
    )
    assert response.status_code == 201
    assert response.json()["duplicates_skipped"] == 4

    response = api.get(
        "/measurements",
        params={"experiment_id": experiment["id"]},
        headers=user["headers"],
    )
    assert response.status_code == 200
    measurements = response.json()
    assert len(measurements) == 1
    measurement = measurements[0]
    assert measurement["update"]["id"] == record["update"]["id"]
    assert measurement["update"]["clock_offset_ms"] == -12.4
    assert measurement["update"]["clock_uncertainty_ms"] == 1.8
    assert measurement["transmission"]["id"] == record["transmission"]["id"]
    assert (
        measurement["reception"]["transmission_id"]
        == record["transmission"]["id"]
    )
    assert measurement["decision"]["decision"] == "SEND"

    response = api.get(
        "/updates",
        params={"experiment_id": experiment["id"]},
        headers=user["headers"],
    )
    assert len(response.json()) == 1

    response = api.get(
        "/receptions",
        params={"experiment_id": experiment["id"]},
        headers=user["headers"],
    )
    assert len(response.json()) == 1


def test_measurement_batch_can_record_a_failed_transmission(
    api, user, experiment, client_ctx, path_ctx
):
    record = measurement_record(path_ctx["id"])
    record["reception"] = None
    record["transmission"]["status"] = "failed"

    response = api.post(
        "/measurements/batch", json=[record], headers=client_ctx["headers"]
    )
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["transmissions_created"] == 1
    assert body["receptions_created"] == 0

    response = api.get(
        "/transmissions",
        params={"experiment_id": experiment["id"]},
        headers=user["headers"],
    )
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["status"] == "failed"

    response = api.get(
        "/measurements",
        params={"experiment_id": experiment["id"]},
        headers=user["headers"],
    )
    assert response.status_code == 200
    assert response.json() == []


def test_measurement_batch_correlation_validation(
    api, client_ctx, path_ctx
):
    record = measurement_record(path_ctx["id"])
    record["reception"]["update_id"] = str(uuid.uuid4())

    response = api.post(
        "/measurements/batch", json=[record], headers=client_ctx["headers"]
    )
    assert response.status_code == 422

    record = measurement_record(path_ctx["id"])
    record["transmission"]["update_id"] = str(uuid.uuid4())

    response = api.post(
        "/measurements/batch", json=[record], headers=client_ctx["headers"]
    )
    assert response.status_code == 422


def test_measurement_batch_is_atomic_on_failure(
    api, user, experiment, client_ctx, path_ctx
):
    first = measurement_record(path_ctx["id"], sequence=1)
    second = measurement_record(path_ctx["id"], sequence=2)
    # Reusing an event id for a different update must reject the whole batch.
    second["transmission"]["event_id"] = first["transmission"]["event_id"]

    response = api.post(
        "/measurements/batch",
        json=[first, second],
        headers=client_ctx["headers"],
    )
    assert response.status_code == 409

    # The first record must not have been committed.
    response = api.get(
        "/updates",
        params={"experiment_id": experiment["id"]},
        headers=user["headers"],
    )
    assert response.status_code == 200
    assert response.json() == []


def test_late_upload_after_experiment_stops(
    api, user, experiment, client_ctx, path_ctx
):
    response = api.post(
        f"/experiments/{experiment['id']}/stop", headers=user["headers"]
    )
    assert response.status_code == 200

    record = measurement_record(path_ctx["id"])
    response = api.post(
        "/measurements/batch", json=[record], headers=client_ctx["headers"]
    )
    assert response.status_code == 201, response.text
    assert response.json()["receptions_created"] == 1
