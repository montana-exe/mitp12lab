# Lab 12 - AI-assisted development

## Author

- Full name: Savenkov Denis Yurievich
- Group: 221331
- Variant: 12
- Domain: freelance platform
- Level: advanced, all 8 advanced tasks

## Architecture

```text
Client / Swagger / curl
        |
        v
FastAPI app
  |-- auth: PBKDF2 password hashing, HMAC JWT-like access token, role checks
  |-- projects: CRUD, owner/admin permissions, safe dynamic updates
  |-- marketplace: proposals, contracts, escrow, reviews, admin report
        |
        v
SQLite database
  |-- foreign keys, CHECK constraints, UNIQUE constraints
  |-- indexes for status, owner, skill, proposal and contract lookups
```

The project intentionally stays lightweight for automated university review: SQLite is used instead of a heavy external database, but the schema still enforces business invariants and the API is covered by unit tests.

## Implemented Advanced Tasks

| Task | Result |
| --- | --- |
| 1. Full web application | FastAPI freelance marketplace with auth, CRUD, reports and role-based access |
| 2. AI code review | See `docs/CODE_REVIEW.md` |
| 3. Local LLM comparison | See `docs/LOCAL_LLM_COMPARISON.md` |
| 4. AI in CI/CD | See `.github/workflows/ai-pr-summary.yml` |
| 5. IDE plugin | See `vscode-extension/` |
| 6. Model comparison | See `docs/MODEL_COMPARISON.md` |
| 7. Tests with 90%+ coverage | See `docs/COVERAGE_REPORT.md` |
| 8. AI hallucination analysis | See `docs/HALLUCINATION_ESSAY.md` |

## Local Setup

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -U pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Run API

```powershell
$env:FREELANCE_DB_PATH="data/freelance.db"
$env:FREELANCE_SECRET_KEY="local-dev-secret"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

FastAPI docs:

- Swagger UI: `http://127.0.0.1:8000/docs`
- Healthcheck: `http://127.0.0.1:8000/health`

## Docker

```powershell
Copy-Item .env.example .env
docker compose up --build
```

`docker-compose.yml` reads `FREELANCE_SECRET_KEY` from the environment with a development fallback and includes an API healthcheck.

## Tests And Coverage

```powershell
python -m pytest -q
```

Expected state after the review fixes:

- Auth and marketplace tests pass.
- `pytest.ini` enforces coverage threshold `90`.
- Coverage is documented in `docs/COVERAGE_REPORT.md`.

## API Examples

Register a client:

```powershell
curl -X POST http://127.0.0.1:8000/auth/register `
  -H "Content-Type: application/json" `
  -d "{\"email\":\"client@example.com\",\"full_name\":\"Client User\",\"role\":\"client\",\"password\":\"strong-password\"}"
```

Login:

```powershell
curl -X POST http://127.0.0.1:8000/auth/login `
  -H "Content-Type: application/json" `
  -d "{\"email\":\"client@example.com\",\"password\":\"strong-password\"}"
```

Create a project:

```powershell
curl -X POST http://127.0.0.1:8000/projects `
  -H "Authorization: Bearer <TOKEN>" `
  -H "Content-Type: application/json" `
  -d "{\"title\":\"Build analytics dashboard\",\"description\":\"Need reliable metrics for freelance marketplace.\",\"budget\":1200,\"required_skill\":\"FastAPI\"}"
```

List projects:

```powershell
curl "http://127.0.0.1:8000/projects?status_filter=open&skill=FastAPI"
```

Create a contract from an accepted proposal:

```powershell
curl -X POST http://127.0.0.1:8000/contracts `
  -H "Authorization: Bearer <CLIENT_TOKEN>" `
  -H "Content-Type: application/json" `
  -d "{\"proposal_id\":1}"
```

## Project Structure

```text
app/                 FastAPI application and SQLite schema
tests/               pytest suite with auth and marketplace workflows
docs/                task reports, review notes, model comparison, coverage
.github/workflows/   tests and optional AI PR summary
vscode-extension/    VS Code command for selected-code prompt preview
```
