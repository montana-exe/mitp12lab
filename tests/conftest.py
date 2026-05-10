from __future__ import annotations

import os
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app import db
from app.main import app


@pytest.fixture()
def client(tmp_path, monkeypatch) -> Iterator[TestClient]:
    monkeypatch.setenv("FREELANCE_DB_PATH", str(tmp_path / "test.db"))
    db.init_db()
    with TestClient(app) as test_client:
        yield test_client


def register_and_login(client: TestClient, email: str, role: str) -> str:
    payload = {
        "email": email,
        "full_name": f"{role.title()} User",
        "role": role,
        "password": "strong-password",
    }
    response = client.post("/auth/register", json=payload)
    assert response.status_code == 201, response.text
    login = client.post("/auth/login", json={"email": email, "password": "strong-password"})
    assert login.status_code == 200, login.text
    return login.json()["access_token"]


@pytest.fixture()
def auth_headers(client: TestClient) -> dict[str, dict[str, str]]:
    return {
        "client": {"Authorization": f"Bearer {register_and_login(client, 'client@example.com', 'client')}"},
        "freelancer": {"Authorization": f"Bearer {register_and_login(client, 'freelancer@example.com', 'freelancer')}"},
        "admin": {"Authorization": f"Bearer {register_and_login(client, 'admin@example.com', 'admin')}"},
    }
