from __future__ import annotations


def test_register_login_and_current_user(api):
    response = api.post(
        "/users/register", json={"username": "alice", "password": "password123"}
    )
    assert response.status_code == 201
    body = response.json()
    assert body["username"] == "alice"
    assert "password" not in body
    assert "password_hash" not in body

    # Duplicate usernames are rejected.
    response = api.post(
        "/users/register", json={"username": "alice", "password": "password123"}
    )
    assert response.status_code == 409

    # Wrong password.
    response = api.post(
        "/users/login", data={"username": "alice", "password": "wrong-password"}
    )
    assert response.status_code == 401

    # Unknown user.
    response = api.post(
        "/users/login", data={"username": "nobody", "password": "password123"}
    )
    assert response.status_code == 401

    response = api.post(
        "/users/login", data={"username": "alice", "password": "password123"}
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    assert response.json()["token_type"] == "bearer"

    response = api.get(
        "/users/me", headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    assert response.json()["username"] == "alice"


def test_update_and_delete_account(api, user):
    response = api.patch(
        "/users/me",
        json={"username": "alice2", "password": "new-password-123"},
        headers=user["headers"],
    )
    assert response.status_code == 200
    assert response.json()["username"] == "alice2"

    response = api.post(
        "/users/login", data={"username": "alice", "password": "password123"}
    )
    assert response.status_code == 401

    response = api.post(
        "/users/login", data={"username": "alice2", "password": "new-password-123"}
    )
    assert response.status_code == 200
    new_headers = {"Authorization": f"Bearer {response.json()['access_token']}"}

    response = api.delete("/users/me", headers=new_headers)
    assert response.status_code == 204

    response = api.post(
        "/users/login", data={"username": "alice2", "password": "new-password-123"}
    )
    assert response.status_code == 401


def test_authentication_is_required(api):
    assert api.get("/users/me").status_code == 401
    assert api.get("/experiments").status_code == 401
    assert api.post("/paths", json={"path_identifier": "wifi"}).status_code == 401


def test_password_length_is_validated(api):
    response = api.post(
        "/users/register", json={"username": "shorty", "password": "short"}
    )
    assert response.status_code == 422


def test_token_alias(api):
    api.post("/users/register", json={"username": "carol", "password": "password123"})
    response = api.post(
        "/token", data={"username": "carol", "password": "password123"}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()
