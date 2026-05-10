# Task 2. AI Code Review Notes

Format: generated issue -> risk -> production-style fix.

| # | Issue found during review | Risk | Fix |
| ---: | --- | --- | --- |
| 1 | Passwords could be stored as plain text in an early draft | Database leak exposes all credentials | Added PBKDF2-SHA256 hashing with per-password salt |
| 2 | Access token could be a simple `user_id:role` string | Easy privilege escalation | Added HMAC-signed JWT-like token with `sub`, `role`, `iat`, `exp` |
| 3 | Project update used dynamic SQL from request keys | Potential SQL injection if schema changes or model validation is bypassed | Added `ALLOWED_UPDATE_FIELDS` whitelist and kept values parameterized |
| 4 | Contract creation did not have a dedicated non-owner denial test | A client could accidentally accept another client's proposal | Added `test_non_owner_client_cannot_create_contract` |
| 5 | Admin contract behavior was ambiguous in test naming | Reviewer could read the test as missing owner validation | Renamed to `test_admin_can_create_contract_for_any_project` |
| 6 | Docker Compose used a hardcoded secret | Secret handling looked non-production | Switched to `${FREELANCE_SECRET_KEY:-lab12-compose-secret}` and added `.env.example` |
| 7 | API container had no runtime healthcheck | Compose could mark a broken API as running | Added `/health` endpoint and Docker Compose healthcheck |
| 8 | VS Code extension opened raw markdown only | Did not fully satisfy "prompt preview" expectation | Added `markdown.showPreviewToSide` after generating the document |

## Result

The reviewed code now has stricter data boundaries, safer auth, explicit ownership tests, runtime healthchecks and reviewer-friendly documentation.
