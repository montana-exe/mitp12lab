from __future__ import annotations

import sqlite3
from contextlib import asynccontextmanager
from collections.abc import Iterable
from typing import Annotated, Any, Optional

from fastapi import Depends, FastAPI, Header, HTTPException, status

from . import db
from .schemas import (
    ContractCreate,
    EscrowCreate,
    LoginRequest,
    ProjectCreate,
    ProjectUpdate,
    ProposalCreate,
    ReviewCreate,
    TokenResponse,
    UserCreate,
)
from .security import create_token, decode_token, hash_password, verify_password

@asynccontextmanager
async def lifespan(_: FastAPI):
    db.init_db()
    yield


app = FastAPI(title="Lab12 Freelance Platform", version="1.0.0", lifespan=lifespan)


ConnectionDep = Annotated[sqlite3.Connection, Depends(db.get_connection)]
ALLOWED_UPDATE_FIELDS = {"title", "description", "budget", "required_skill", "status"}


def row_to_dict(row: Optional[sqlite3.Row]) -> Optional[dict[str, Any]]:
    return dict(row) if row is not None else None


def require_roles(*roles: str):
    def dependency(
        conn: ConnectionDep,
        authorization: Annotated[Optional[str], Header()] = None,
    ) -> dict[str, Any]:
        if not authorization or not authorization.lower().startswith("bearer "):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="missing bearer token")
        token = authorization.split(" ", 1)[1]
        try:
            payload = decode_token(token)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc

        user = row_to_dict(conn.execute("SELECT * FROM users WHERE id = ?", (payload["sub"],)).fetchone())
        if not user or not user["is_active"]:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="inactive or missing user")
        if roles and user["role"] not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="not enough permissions")
        return user

    return dependency


CurrentUser = Annotated[dict[str, Any], Depends(require_roles())]
ClientUser = Annotated[dict[str, Any], Depends(require_roles("client", "admin"))]
FreelancerUser = Annotated[dict[str, Any], Depends(require_roles("freelancer"))]
AdminUser = Annotated[dict[str, Any], Depends(require_roles("admin"))]


def ensure_project_owner(project: dict[str, Any], user: dict[str, Any]) -> None:
    if user["role"] != "admin" and project["owner_id"] != user["id"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="project owner required")


def fetch_one_or_404(conn: sqlite3.Connection, query: str, args: Iterable[Any], name: str) -> dict[str, Any]:
    item = row_to_dict(conn.execute(query, tuple(args)).fetchone())
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"{name} not found")
    return item


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/auth/register", status_code=status.HTTP_201_CREATED)
def register(payload: UserCreate, conn: ConnectionDep) -> dict[str, Any]:
    try:
        cursor = conn.execute(
            """
            INSERT INTO users(email, full_name, role, password_hash)
            VALUES (?, ?, ?, ?)
            """,
            (payload.email.lower(), payload.full_name, payload.role, hash_password(payload.password)),
        )
    except sqlite3.IntegrityError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="email already registered") from exc
    return fetch_one_or_404(conn, "SELECT id, email, full_name, role, is_active FROM users WHERE id = ?", (cursor.lastrowid,), "user")


@app.post("/auth/login", response_model=TokenResponse)
def login(payload: LoginRequest, conn: ConnectionDep) -> TokenResponse:
    user = row_to_dict(conn.execute("SELECT * FROM users WHERE email = ?", (payload.email.lower(),)).fetchone())
    if not user or not verify_password(payload.password, user["password_hash"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid credentials")
    return TokenResponse(access_token=create_token(user["id"], user["role"]))


@app.get("/users/me")
def me(user: CurrentUser) -> dict[str, Any]:
    return {k: user[k] for k in ("id", "email", "full_name", "role", "is_active")}


@app.get("/admin/users")
def list_users(_: AdminUser, conn: ConnectionDep) -> list[dict[str, Any]]:
    rows = conn.execute("SELECT id, email, full_name, role, is_active FROM users ORDER BY id").fetchall()
    return [dict(row) for row in rows]


@app.post("/projects", status_code=status.HTTP_201_CREATED)
def create_project(payload: ProjectCreate, user: ClientUser, conn: ConnectionDep) -> dict[str, Any]:
    cursor = conn.execute(
        """
        INSERT INTO projects(owner_id, title, description, budget, required_skill)
        VALUES (?, ?, ?, ?, ?)
        """,
        (user["id"], payload.title, payload.description, payload.budget, payload.required_skill),
    )
    return fetch_one_or_404(conn, "SELECT * FROM projects WHERE id = ?", (cursor.lastrowid,), "project")


@app.get("/projects")
def list_projects(conn: ConnectionDep, status_filter: Optional[str] = None, skill: Optional[str] = None) -> list[dict[str, Any]]:
    query = "SELECT * FROM projects WHERE 1=1"
    args: list[Any] = []
    if status_filter:
        query += " AND status = ?"
        args.append(status_filter)
    if skill:
        query += " AND lower(required_skill) = lower(?)"
        args.append(skill)
    query += " ORDER BY id"
    return [dict(row) for row in conn.execute(query, args).fetchall()]


@app.get("/projects/{project_id}")
def get_project(project_id: int, conn: ConnectionDep) -> dict[str, Any]:
    return fetch_one_or_404(conn, "SELECT * FROM projects WHERE id = ?", (project_id,), "project")


@app.put("/projects/{project_id}")
def update_project(project_id: int, payload: ProjectUpdate, user: ClientUser, conn: ConnectionDep) -> dict[str, Any]:
    project = fetch_one_or_404(conn, "SELECT * FROM projects WHERE id = ?", (project_id,), "project")
    ensure_project_owner(project, user)
    data = {
        key: value
        for key, value in payload.model_dump(exclude_unset=True).items()
        if key in ALLOWED_UPDATE_FIELDS
    }
    if data:
        assignments = ", ".join(f"{key} = ?" for key in data)
        conn.execute(
            f"UPDATE projects SET {assignments}, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (*data.values(), project_id),
        )
    return fetch_one_or_404(conn, "SELECT * FROM projects WHERE id = ?", (project_id,), "project")


@app.delete("/projects/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(project_id: int, user: ClientUser, conn: ConnectionDep) -> None:
    project = fetch_one_or_404(conn, "SELECT * FROM projects WHERE id = ?", (project_id,), "project")
    ensure_project_owner(project, user)
    conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))


@app.post("/projects/{project_id}/proposals", status_code=status.HTTP_201_CREATED)
def create_proposal(project_id: int, payload: ProposalCreate, user: FreelancerUser, conn: ConnectionDep) -> dict[str, Any]:
    project = fetch_one_or_404(conn, "SELECT * FROM projects WHERE id = ?", (project_id,), "project")
    if project["status"] != "open":
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="project is not open")
    try:
        cursor = conn.execute(
            """
            INSERT INTO proposals(project_id, freelancer_id, cover_letter, bid_amount, estimated_days)
            VALUES (?, ?, ?, ?, ?)
            """,
            (project_id, user["id"], payload.cover_letter, payload.bid_amount, payload.estimated_days),
        )
    except sqlite3.IntegrityError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="proposal already exists") from exc
    return fetch_one_or_404(conn, "SELECT * FROM proposals WHERE id = ?", (cursor.lastrowid,), "proposal")


@app.post("/contracts", status_code=status.HTTP_201_CREATED)
def create_contract(payload: ContractCreate, user: ClientUser, conn: ConnectionDep) -> dict[str, Any]:
    proposal = fetch_one_or_404(conn, "SELECT * FROM proposals WHERE id = ?", (payload.proposal_id,), "proposal")
    project = fetch_one_or_404(conn, "SELECT * FROM projects WHERE id = ?", (proposal["project_id"],), "project")
    ensure_project_owner(project, user)
    if proposal["status"] != "pending":
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="proposal already processed")

    with conn:
        cursor = conn.execute(
            """
            INSERT INTO contracts(project_id, proposal_id, client_id, freelancer_id, agreed_amount)
            VALUES (?, ?, ?, ?, ?)
            """,
            (project["id"], proposal["id"], project["owner_id"], proposal["freelancer_id"], proposal["bid_amount"]),
        )
        conn.execute("UPDATE proposals SET status = 'accepted' WHERE id = ?", (proposal["id"],))
        conn.execute("UPDATE proposals SET status = 'rejected' WHERE project_id = ? AND id != ?", (project["id"], proposal["id"]))
        conn.execute("UPDATE projects SET status = 'in_progress' WHERE id = ?", (project["id"],))
    return fetch_one_or_404(conn, "SELECT * FROM contracts WHERE id = ?", (cursor.lastrowid,), "contract")


@app.post("/contracts/{contract_id}/escrow", status_code=status.HTTP_201_CREATED)
def fund_escrow(contract_id: int, payload: EscrowCreate, user: ClientUser, conn: ConnectionDep) -> dict[str, Any]:
    contract = fetch_one_or_404(conn, "SELECT * FROM contracts WHERE id = ?", (contract_id,), "contract")
    if user["role"] != "admin" and contract["client_id"] != user["id"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="contract client required")
    cursor = conn.execute(
        "INSERT INTO escrow_payments(contract_id, amount) VALUES (?, ?)",
        (contract_id, payload.amount),
    )
    return fetch_one_or_404(conn, "SELECT * FROM escrow_payments WHERE id = ?", (cursor.lastrowid,), "escrow payment")


@app.post("/contracts/{contract_id}/complete")
def complete_contract(contract_id: int, user: ClientUser, conn: ConnectionDep) -> dict[str, Any]:
    contract = fetch_one_or_404(conn, "SELECT * FROM contracts WHERE id = ?", (contract_id,), "contract")
    if user["role"] != "admin" and contract["client_id"] != user["id"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="contract client required")
    conn.execute("UPDATE contracts SET status = 'completed' WHERE id = ?", (contract_id,))
    conn.execute("UPDATE projects SET status = 'completed' WHERE id = ?", (contract["project_id"],))
    conn.execute("UPDATE escrow_payments SET status = 'released' WHERE contract_id = ? AND status = 'held'", (contract_id,))
    return fetch_one_or_404(conn, "SELECT * FROM contracts WHERE id = ?", (contract_id,), "contract")


@app.post("/contracts/{contract_id}/reviews", status_code=status.HTTP_201_CREATED)
def create_review(contract_id: int, payload: ReviewCreate, user: CurrentUser, conn: ConnectionDep) -> dict[str, Any]:
    contract = fetch_one_or_404(conn, "SELECT * FROM contracts WHERE id = ?", (contract_id,), "contract")
    if contract["status"] != "completed":
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="contract must be completed first")
    if user["id"] == contract["client_id"]:
        reviewee_id = contract["freelancer_id"]
    elif user["id"] == contract["freelancer_id"]:
        reviewee_id = contract["client_id"]
    else:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="contract participant required")
    try:
        cursor = conn.execute(
            """
            INSERT INTO reviews(contract_id, reviewer_id, reviewee_id, rating, comment)
            VALUES (?, ?, ?, ?, ?)
            """,
            (contract_id, user["id"], reviewee_id, payload.rating, payload.comment),
        )
    except sqlite3.IntegrityError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="review already exists") from exc
    return fetch_one_or_404(conn, "SELECT * FROM reviews WHERE id = ?", (cursor.lastrowid,), "review")


@app.get("/reports/marketplace")
def marketplace_report(_: AdminUser, conn: ConnectionDep) -> dict[str, Any]:
    project_counts = conn.execute("SELECT status, COUNT(*) AS count FROM projects GROUP BY status").fetchall()
    revenue = conn.execute(
        """
        SELECT COALESCE(SUM(agreed_amount), 0) AS total_contract_value,
               COUNT(*) AS contract_count
        FROM contracts
        """
    ).fetchone()
    top_skills = conn.execute(
        """
        SELECT required_skill, COUNT(*) AS project_count, AVG(budget) AS avg_budget
        FROM projects
        GROUP BY required_skill
        ORDER BY project_count DESC, required_skill
        LIMIT 5
        """
    ).fetchall()
    return {
        "projects_by_status": [dict(row) for row in project_counts],
        "total_contract_value": float(revenue["total_contract_value"]),
        "contract_count": int(revenue["contract_count"]),
        "top_skills": [dict(row) for row in top_skills],
    }
