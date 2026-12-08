from __future__ import annotations


def test_experiment_lifecycle(api, user):
    response = api.post(
        "/experiments",
        json={
            "name": "trial",
            "description": "first",
            "configuration": {"theta_drop": 0.2},
            "algorithm_version": "1.0",
        },
        headers=user["headers"],
    )
    assert response.status_code == 201
    experiment = response.json()
    assert experiment["status"] == "created"
    assert experiment["started_at"] is None

    experiment_id = experiment["id"]

    response = api.get(
        f"/experiments/{experiment_id}/status", headers=user["headers"]
    )
    assert response.status_code == 200
    assert response.json()["status"] == "created"

    response = api.post(
        f"/experiments/{experiment_id}/start", headers=user["headers"]
    )
    assert response.status_code == 200
    assert response.json()["status"] == "running"
    assert response.json()["started_at"] is not None

    # Starting twice is invalid.
    response = api.post(
        f"/experiments/{experiment_id}/start", headers=user["headers"]
    )
    assert response.status_code == 409

    response = api.patch(
        f"/experiments/{experiment_id}",
        json={"name": "renamed", "description": "updated"},
        headers=user["headers"],
    )
    assert response.status_code == 200
    assert response.json()["name"] == "renamed"

    response = api.post(
        f"/experiments/{experiment_id}/stop", headers=user["headers"]
    )
    assert response.status_code == 200
    assert response.json()["status"] == "stopped"
    assert response.json()["ended_at"] is not None

    response = api.post(
        f"/experiments/{experiment_id}/stop", headers=user["headers"]
    )
    assert response.status_code == 409


def test_abort_experiment(api, user):
    response = api.post(
        "/experiments", json={"name": "abort me"}, headers=user["headers"]
    )
    experiment_id = response.json()["id"]

    response = api.post(
        f"/experiments/{experiment_id}/abort", headers=user["headers"]
    )
    assert response.status_code == 200
    assert response.json()["status"] == "aborted"

    response = api.post(
        f"/experiments/{experiment_id}/abort", headers=user["headers"]
    )
    assert response.status_code == 409


def test_experiment_ownership(api, user, other_user, experiment):
    experiment_id = experiment["id"]

    response = api.get(f"/experiments/{experiment_id}", headers=other_user["headers"])
    assert response.status_code == 404

    response = api.get("/experiments", headers=other_user["headers"])
    assert response.status_code == 200
    assert response.json() == []

    response = api.patch(
        f"/experiments/{experiment_id}",
        json={"name": "hijack"},
        headers=other_user["headers"],
    )
    assert response.status_code == 404

    response = api.get("/experiments", headers=user["headers"])
    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [experiment_id]
