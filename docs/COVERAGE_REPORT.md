# Task 7. Unit Tests And Coverage

## Command

```powershell
python -m pytest -q
```

`pytest.ini` enforces:

```ini
addopts = --cov=app --cov-report=term-missing --cov-fail-under=90
```

## Latest Verified Result

- Tests: `10 passed`
- Total coverage: `94.31%`
- Required minimum: `90%`
- Environment: local `.venv`, Python 3.10.6, Windows

## Covered Areas

- Registration, duplicate registration, login and invalid password.
- Invalid email validation and tampered token rejection.
- Protected endpoint access without token.
- Admin-only user listing.
- Project CRUD and filters.
- Freelancer denial for project creation.
- Proposal creation and duplicate proposal rejection.
- Contract, escrow, completion, review and marketplace report flow.
- Non-owner client denial for contract creation.
- Admin override for creating a contract on any project.

## Testing Strategy

1. Cover the happy path for each business entity.
2. Add explicit negative cases for `401`, `403`, `404`, `409` and validation errors.
3. Keep assertions outside broad exception handlers so failing behavior cannot be hidden.
4. Use coverage only as a safety net; business invariants are tested directly.
