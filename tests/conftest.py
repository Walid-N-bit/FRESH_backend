from __future__ import annotations

import os

# Configure the application for tests before importing it.  The real database
# engine is never used because ``get_db`` is overridden below.
os.environ["ENV"] = "development"
os.environ["SECRET_KEY"] = "test-secret-key-not-for-production"
os.environ["ACCESS_TOKEN_EXP_MIN"] = "60"
os.environ["DATABASE_URL"] = "sqlite://"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models
from app.database.base import Base
from app.database.session import get_db
from app.main import app

# Set TEST_DATABASE_URL to a PostgreSQL URL to run the suite against PostgreSQL
# instead of the default in-memory SQLite database.
TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL")


@pytest.fixture()
def db_engine():
    if TEST_DATABASE_URL:
        engine = create_engine(TEST_DATABASE_URL, pool_pre_ping=True)
        Base.metadata.drop_all(engine)
        Base.metadata.create_all(engine)
        try:
            yield engine
        finally:
            Base.metadata.drop_all(engine)
            engine.dispose()
        return

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def _enable_foreign_keys(dbapi_connection, connection_record):  # pragma: no cover
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(engine)
    try:
        yield engine
    finally:
        Base.metadata.drop_all(engine)
        engine.dispose()


@pytest.fixture()
def api(db_engine):
    testing_session_local = sessionmaker(bind=db_engine, expire_on_commit=False)

    def override_get_db():
        session = testing_session_local()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def register_and_login(api: TestClient, username: str, password: str = "password123") -> dict:
    registered = api.post(
        "/users/register", json={"username": username, "password": password}
    )
    assert registered.status_code == 201, registered.text

    response = api.post(
        "/users/login", data={"username": username, "password": password}
    )
    assert response.status_code == 200, response.text
    token = response.json()["access_token"]
    return {
        "id": registered.json()["id"],
        "username": username,
        "password": password,
        "headers": {"Authorization": f"Bearer {token}"},
    }


@pytest.fixture()
def user(api):
    return register_and_login(api, "alice")


@pytest.fixture()
def other_user(api):
    return register_and_login(api, "bob")


@pytest.fixture()
def experiment(api, user):
    response = api.post(
        "/experiments",
        json={
            "name": "FRESH trial",
            "description": "two laptops",
            "configuration": {"alpha": 0.25},
            "algorithm_version": "1.0",
        },
        headers=user["headers"],
    )
    assert response.status_code == 201, response.text
    experiment = response.json()

    response = api.post(
        f"/experiments/{experiment['id']}/start", headers=user["headers"]
    )
    assert response.status_code == 200, response.text
    return response.json()


@pytest.fixture()
def client_ctx(api, experiment):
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
    assert response.status_code == 201, response.text
    body = response.json()
    return {
        "id": body["client"]["id"],
        "token": body["client_token"],
        "headers": {"Authorization": f"Bearer {body['client_token']}"},
        "experiment_id": experiment["id"],
    }


@pytest.fixture()
def path_ctx(api, client_ctx):
    response = api.post(
        "/paths",
        json={
            "path_identifier": "wifi",
            "interface_name": "wlan0",
            "technology": "Wi-Fi",
            "source_address": "192.0.2.10",
        },
        headers=client_ctx["headers"],
    )
    assert response.status_code == 201, response.text
    return response.json()
