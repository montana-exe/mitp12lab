from fastapi.testclient import TestClient

from conftest import register_and_login


def create_project(client: TestClient, headers: dict[str, str]) -> int:
    response = client.post(
        "/projects",
        headers=headers,
        json={
            "title": "Build a freelance dashboard",
            "description": "Need a reliable analytics dashboard for a freelance marketplace.",
            "budget": 1200,
            "required_skill": "FastAPI",
        },
    )
    assert response.status_code == 201, response.text
    return response.json()["id"]


def create_proposal(client: TestClient, project_id: int, headers: dict[str, str]) -> int:
    response = client.post(
        f"/projects/{project_id}/proposals",
        headers=headers,
        json={
            "cover_letter": "I have built marketplace APIs and can deliver this feature safely.",
            "bid_amount": 950,
            "estimated_days": 12,
        },
    )
    assert response.status_code == 201, response.text
    return response.json()["id"]


def test_project_crud_and_filters(client: TestClient, auth_headers: dict[str, dict[str, str]]) -> None:
    project_id = create_project(client, auth_headers["client"])

    listed = client.get("/projects", params={"status_filter": "open", "skill": "FastAPI"})
    assert listed.status_code == 200
    assert [project["id"] for project in listed.json()] == [project_id]

    fetched = client.get(f"/projects/{project_id}")
    assert fetched.status_code == 200
    assert fetched.json()["budget"] == 1200

    updated = client.put(
        f"/projects/{project_id}",
        headers=auth_headers["client"],
        json={"budget": 1500, "required_skill": "Python"},
    )
    assert updated.status_code == 200
    assert updated.json()["budget"] == 1500

    missing = client.get("/projects/9999")
    assert missing.status_code == 404

    deleted = client.delete(f"/projects/{project_id}", headers=auth_headers["client"])
    assert deleted.status_code == 204


def test_freelancer_cannot_create_project(client: TestClient, auth_headers: dict[str, dict[str, str]]) -> None:
    response = client.post(
        "/projects",
        headers=auth_headers["freelancer"],
        json={
            "title": "Invalid project",
            "description": "Freelancer should not be allowed to create a client project.",
            "budget": 100,
            "required_skill": "Go",
        },
    )

    assert response.status_code == 403


def test_contract_escrow_review_and_report(client: TestClient, auth_headers: dict[str, dict[str, str]]) -> None:
    project_id = create_project(client, auth_headers["client"])
    proposal_id = create_proposal(client, project_id, auth_headers["freelancer"])

    duplicate = client.post(
        f"/projects/{project_id}/proposals",
        headers=auth_headers["freelancer"],
        json={
            "cover_letter": "I have built marketplace APIs and can deliver this feature safely.",
            "bid_amount": 900,
            "estimated_days": 10,
        },
    )
    assert duplicate.status_code == 409

    contract = client.post("/contracts", headers=auth_headers["client"], json={"proposal_id": proposal_id})
    assert contract.status_code == 201, contract.text
    contract_id = contract.json()["id"]

    closed_project_proposal = client.post(
        f"/projects/{project_id}/proposals",
        headers=auth_headers["freelancer"],
        json={
            "cover_letter": "Trying after project is already in progress.",
            "bid_amount": 900,
            "estimated_days": 10,
        },
    )
    assert closed_project_proposal.status_code == 409

    escrow = client.post(f"/contracts/{contract_id}/escrow", headers=auth_headers["client"], json={"amount": 950})
    assert escrow.status_code == 201
    assert escrow.json()["status"] == "held"

    completed = client.post(f"/contracts/{contract_id}/complete", headers=auth_headers["client"])
    assert completed.status_code == 200
    assert completed.json()["status"] == "completed"

    review = client.post(
        f"/contracts/{contract_id}/reviews",
        headers=auth_headers["client"],
        json={"rating": 5, "comment": "Delivered exactly what was agreed."},
    )
    assert review.status_code == 201
    assert review.json()["rating"] == 5

    duplicate_review = client.post(
        f"/contracts/{contract_id}/reviews",
        headers=auth_headers["client"],
        json={"rating": 4, "comment": "Second review should be rejected."},
    )
    assert duplicate_review.status_code == 409

    report = client.get("/reports/marketplace", headers=auth_headers["admin"])
    assert report.status_code == 200
    body = report.json()
    assert body["total_contract_value"] == 950
    assert body["contract_count"] == 1
    assert body["top_skills"][0]["required_skill"] == "FastAPI"


def test_non_owner_client_cannot_create_contract(client: TestClient, auth_headers: dict[str, dict[str, str]]) -> None:
    project_id = create_project(client, auth_headers["client"])
    proposal_id = create_proposal(client, project_id, auth_headers["freelancer"])
    other_client_headers = {
        "Authorization": f"Bearer {register_and_login(client, 'other-client@example.com', 'client')}"
    }

    response = client.post("/contracts", headers=other_client_headers, json={"proposal_id": proposal_id})

    assert response.status_code == 403


def test_admin_can_create_contract_for_any_project(client: TestClient, auth_headers: dict[str, dict[str, str]]) -> None:
    project_id = create_project(client, auth_headers["client"])
    proposal_id = create_proposal(client, project_id, auth_headers["freelancer"])

    response = client.post("/contracts", headers=auth_headers["admin"], json={"proposal_id": proposal_id})

    assert response.status_code == 201
