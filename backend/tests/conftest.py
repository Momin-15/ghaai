import pytest
from fastapi.testclient import TestClient

from app.core.db import reset_client
from app.main import app


@pytest.fixture()
def client():
    reset_client()  # fresh in-memory mongomock database per test
    return TestClient(app)


@pytest.fixture()
def auth_headers(client):
    client.post("/auth/register", json={"email": "test@example.com", "password": "pass1234"})
    token = client.post("/auth/login", json={"email": "test@example.com", "password": "pass1234"}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
