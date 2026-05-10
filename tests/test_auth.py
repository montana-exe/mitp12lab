from fastapi.testclient import TestClient

from app.security import create_token


def test_register_login_and_me(client: TestClient) -> None:
    created = client.post(
        "/auth/register",
        json={
            "email": "owner@example.com",
            "full_name": "Project Owner",
            "role": "client",
            "password": "strong-password",
        },
    )
    assert created.status_code == 201
    assert created.json()["email"] == "owner@example.com"

    duplicate = client.post(
        "/auth/register",
        json={
            "email": "owner@example.com",
            "full_name": "Project Owner",
            "role": "client",
            "password": "strong-password",
        },
    )
    assert duplicate.status_code == 409

    bad_login = client.post("/auth/login", json={"email": "owner@example.com", "password": "wrong-password"})
    assert bad_login.status_code == 401

    login = client.post("/auth/login", json={"email": "owner@example.com", "password": "strong-password"})
    assert login.status_code == 200
    token = login.json()["access_token"]

    me = client.get("/users/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["role"] == "client"


def test_protected_endpoint_requires_token(client: TestClient) -> None:
    response = client.get("/users/me")

    assert response.status_code == 401


def test_invalid_email_is_rejected(client: TestClient) -> None:
    response = client.post(
        "/auth/register",
        json={
            "email": "not-an-email",
            "full_name": "Invalid User",
            "role": "client",
            "password": "strong-password",
        },
    )

    assert response.status_code == 422


def test_tampered_token_is_rejected(client: TestClient) -> None:
    token = create_token(1, "client")
    tampered = token[:-1] + ("a" if token[-1] != "a" else "b")

    response = client.get("/users/me", headers={"Authorization": f"Bearer {tampered}"})

    assert response.status_code == 401


def test_admin_can_list_users(client: TestClient, auth_headers: dict[str, dict[str, str]]) -> None:
    forbidden = client.get("/admin/users", headers=auth_headers["client"])
    assert forbidden.status_code == 403

    response = client.get("/admin/users", headers=auth_headers["admin"])
    assert response.status_code == 200
    assert len(response.json()) == 3
