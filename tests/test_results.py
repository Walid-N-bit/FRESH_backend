from __future__ import annotations

import uuid

from tests.helpers import measurement_record, probe


def _seed(api, user, experiment, client_ctx, path_ctx):
    record = measurement_record(path_ctx["id"])
    response = api.post(
        "/measurements/batch", json=[record], headers=client_ctx["headers"]
    )
    assert response.status_code == 201, response.text

    observations = [
        probe(str(uuid.uuid4()), "wifi", 0, True, 12.0),
        probe(str(uuid.uuid4()), "wifi", 1, False, None),
    ]
    response = api.post(
        "/measurements/probes/batch",
        json=observations,
        headers=client_ctx["headers"],
    )
    assert response.status_code == 201, response.text
    return record


def test_results_events_and_export(
    api, user, other_user, experiment, client_ctx, path_ctx
):
    record = _seed(api, user, experiment, client_ctx, path_ctx)

    response = api.get(
        f"/experiments/{experiment['id']}/results", headers=user["headers"]
    )
    assert response.status_code == 200, response.text
    results = response.json()
    assert results["counts"] == {
        "clients": 1,
        "paths": 1,
        "updates": 1,
        "decisions": 1,
        "transmissions": 1,
        "receptions": 1,
        "probe_observations": 2,
    }
    assert results["totals"]["transmitted_payload_bytes"] == 1024
    assert results["totals"]["received_payload_bytes"] == 1024

    response = api.get(
        f"/experiments/{experiment['id']}/events", headers=user["headers"]
    )
    assert response.status_code == 200
    events = response.json()
    assert len(events["updates"]) == 1
    assert len(events["decisions"]) == 1
    assert len(events["transmissions"]) == 1
    assert len(events["receptions"]) == 1
    assert len(events["probe_observations"]) == 2

    response = api.get(
        f"/experiments/{experiment['id']}/export", headers=user["headers"]
    )
    assert response.status_code == 200
    export = response.json()
    assert export["experiment"]["id"] == experiment["id"]
    assert len(export["clients"]) == 1
    assert len(export["paths"]) == 1
    assert export["updates"][0]["id"] == record["update"]["id"]
    assert export["transmissions"][0]["id"] == record["transmission"]["id"]

    # Results are private to the experiment owner.
    response = api.get(
        f"/experiments/{experiment['id']}/results", headers=other_user["headers"]
    )
    assert response.status_code == 404

    response = api.get(
        f"/experiments/{experiment['id']}/export", headers=other_user["headers"]
    )
    assert response.status_code == 404


def test_results_are_empty_for_new_experiment(api, user):
    response = api.post(
        "/experiments", json={"name": "empty"}, headers=user["headers"]
    )
    experiment_id = response.json()["id"]

    response = api.get(
        f"/experiments/{experiment_id}/results", headers=user["headers"]
    )
    assert response.status_code == 200
    body = response.json()
    assert body["counts"]["updates"] == 0
    assert body["totals"]["transmitted_payload_bytes"] == 0
