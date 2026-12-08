from __future__ import annotations


def test_client_registration_and_management(api, user, experiment):
    response = api.post(
        "/clients/register",
        json={
            "experiment_id": experiment["id"],
            "client_name": "laptop-1",
            "os_name": "Linux",
            "os_version": "6.8",
            "client_version": "0.1.0",
        },
    )
    assert response.status_code == 201
    body = response.json()
    assert body["client"]["client_name"] == "laptop-1"
    assert body["client_token"]
    assert "client_token_hash" not in body["client"]

    # Duplicate client names within an experiment are rejected.
    response = api.post(
        "/clients/register",
        json={"experiment_id": experiment["id"], "client_name": "laptop-1"},
    )
    assert response.status_code == 409

    client_id = body["client"]["id"]

    response = api.get(
        "/clients", params={"experiment_id": experiment["id"]}, headers=user["headers"]
    )
    assert response.status_code == 200
    assert len(response.json()) == 1

    response = api.get(f"/clients/{client_id}", headers=user["headers"])
    assert response.status_code == 200

    response = api.patch(
        f"/clients/{client_id}",
        json={"client_name": "laptop-renamed"},
        headers=user["headers"],
    )
    assert response.status_code == 200
    assert response.json()["client_name"] == "laptop-renamed"


def test_client_registration_rules(api, user, experiment):
    response = api.post(
        "/clients/register",
        json={
            "experiment_id": "00000000-0000-0000-0000-000000000000",
            "client_name": "ghost",
        },
    )
    assert response.status_code == 404

    # Stopped experiments do not accept new clients.
    api.post(f"/experiments/{experiment['id']}/stop", headers=user["headers"])
    response = api.post(
        "/clients/register",
        json={"experiment_id": experiment["id"], "client_name": "late"},
    )
    assert response.status_code == 409


def test_path_crud(api, user, client_ctx):
    response = api.post(
        "/paths",
        json={
            "path_identifier": "lte",
            "interface_name": "wwan0",
            "technology": "cellular",
        },
        headers=client_ctx["headers"],
    )
    assert response.status_code == 201
    path = response.json()
    assert path["path_identifier"] == "lte"

    # Duplicate identifiers for the same client are rejected.
    response = api.post(
        "/paths",
        json={"path_identifier": "lte"},
        headers=client_ctx["headers"],
    )
    assert response.status_code == 409

    response = api.get(
        f"/clients/{client_ctx['id']}/paths", headers=user["headers"]
    )
    assert response.status_code == 200
    assert len(response.json()) == 1

    response = api.patch(
        f"/paths/{path['id']}",
        json={"technology": "4G"},
        headers=client_ctx["headers"],
    )
    assert response.status_code == 200
    assert response.json()["technology"] == "4G"

    response = api.delete(
        f"/paths/{path['id']}", headers=client_ctx["headers"]
    )
    assert response.status_code == 204

    response = api.get(
        f"/clients/{client_ctx['id']}/paths", headers=user["headers"]
    )
    assert response.status_code == 200
    assert response.json() == []


def test_path_authorization(api, user, other_user, experiment, client_ctx):
    # A client token from another client cannot modify this client's path.
    response = api.post(
        "/clients/register",
        json={"experiment_id": experiment["id"], "client_name": "laptop-2"},
    )
    other_client_headers = {
        "Authorization": f"Bearer {response.json()['client_token']}"
    }

    response = api.post(
        "/paths",
        json={"path_identifier": "wifi"},
        headers=other_client_headers,
    )
    assert response.status_code == 201
    other_path_id = response.json()["id"]

    response = api.patch(
        f"/paths/{other_path_id}",
        json={"technology": "Wi-Fi 6"},
        headers=client_ctx["headers"],
    )
    assert response.status_code == 403

    # Another user cannot list this experiment's client paths.
    response = api.get(
        f"/clients/{client_ctx['id']}/paths", headers=other_user["headers"]
    )
    assert response.status_code == 404
