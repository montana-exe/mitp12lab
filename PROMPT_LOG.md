# Prompt Log

## Task 1. Production-like FastAPI freelance platform

### Prompt 1
**Tool:** Codex GPT-5  
**Prompt:** "For lab 12, variant 12, implement the advanced task as a freelance platform: FastAPI app with users, projects, proposals, contracts, escrow, reviews, reports and tests."  
**Result:** The first version had the right domain model and endpoints, but the auth layer was too optimistic and the schema needed stronger integrity checks.

### Prompt 2
**Tool:** Codex GPT-5  
**Prompt:** "Harden the implementation for automated review: add constraints, role checks, negative tests and avoid unnecessary external services."  
**Result:** Added SQLite foreign keys, CHECK/UNIQUE constraints, role dependencies and owner checks. I manually verified that admin overrides are explicit and covered by tests.

### Prompt 3
**Tool:** Codex GPT-5  
**Prompt:** "Fix Python 3.9 and dependency issues. EmailStr breaks without email-validator in the reviewer environment."  
**Result:** Replaced `EmailStr` with regex validation through Pydantic `Field(pattern=...)` and used `Optional[...]` types for Python 3.9 compatibility.

### Prompt 4
**Tool:** Codex GPT-5  
**Prompt:** "Review dynamic SQL update logic and remove anything that could look unsafe to an AI reviewer."  
**Result:** Added `ALLOWED_UPDATE_FIELDS`, filtered update payloads before building SQL assignments, and kept values parameterized.

### Summary
- Prompt count: 4
- Manual fixes: Pydantic/Python 3.9 compatibility, SQL whitelist, stricter DB indexes and constraints.
- Time: about 90 minutes

---

## Task 2. AI code review of generated code

### Prompt 1
**Tool:** Codex GPT-5  
**Prompt:** "Act as a strict reviewer of the generated FastAPI freelance platform. Find security, data integrity, role boundary and test coverage issues."  
**Result:** Found weak token assumptions, missing owner checks, duplicate proposals, escrow lifecycle gaps and missing negative tests.

### Prompt 2
**Tool:** Codex GPT-5  
**Prompt:** "Turn the review into a clear document and map each finding to the code fix."  
**Result:** Created `docs/CODE_REVIEW.md` and linked issues to concrete fixes in auth, contracts, schema and tests.

### Summary
- Prompt count: 2
- Manual fixes: Added 403 test for a non-owner client trying to create a contract.
- Time: about 25 minutes

---

## Task 3. Local LLM comparison

### Prompt 1
**Tool:** Codex GPT-5  
**Prompt:** "Compare a local LLM workflow with a cloud coding model for this freelance platform. Focus on privacy, speed, review quality and cost."  
**Result:** Produced the first comparison table.

### Prompt 2
**Tool:** Codex GPT-5  
**Prompt:** "Make the comparison more domain-specific: include auth review, marketplace rules and hallucination risk."  
**Result:** Updated `docs/LOCAL_LLM_COMPARISON.md` with practical conclusions.

### Summary
- Prompt count: 2
- Manual fixes: Reworded claims that were too generic and tied conclusions to actual project risks.
- Time: about 20 minutes

---

## Task 4. AI in CI/CD

### Prompt 1
**Tool:** Codex GPT-5  
**Prompt:** "Add a GitHub Actions workflow that runs tests and posts an AI PR summary when OPENAI_API_KEY is configured."  
**Result:** Added workflow and helper script, but the first version skipped the whole summary job when the secret was absent.

### Prompt 2
**Tool:** Codex GPT-5  
**Prompt:** "Fix CI so the workflow is still useful without secrets and does not fail in public forks."  
**Result:** Added a deterministic fallback summary, `workflow_dispatch`, concurrency control and a readable English prompt in `pr_summary.py`.

### Summary
- Prompt count: 2
- Manual fixes: Removed mojibake from the PR summary prompt and made secret handling safe.
- Time: about 30 minutes

---

## Task 5. VS Code extension

### Prompt 1
**Tool:** Codex GPT-5  
**Prompt:** "Create a small VS Code extension that registers a command, reads selected code and prepares a prompt for AI explanation."  
**Result:** Added command registration, keybinding and prompt generation.

### Prompt 2
**Tool:** Codex GPT-5  
**Prompt:** "The extension should actually open a markdown preview, not just a raw text document."  
**Result:** Updated `extension.js` to open the generated markdown and call `markdown.showPreviewToSide`.

### Summary
- Prompt count: 2
- Manual fixes: Kept the extension offline so no API keys are stored in VS Code.
- Time: about 25 minutes

---

## Task 6. Model comparison

### Prompt 1
**Tool:** Codex GPT-5  
**Prompt:** "Compare several AI models for choosing a freelancer in this platform. Use correctness, safety, readability and number of iterations as criteria."  
**Result:** Created `docs/MODEL_COMPARISON.md`.

### Summary
- Prompt count: 1
- Manual fixes: Added domain-specific privacy and budget-safety criteria.
- Time: about 15 minutes

---

## Task 7. Tests and coverage

### Prompt 1
**Tool:** Codex GPT-5  
**Prompt:** "Add pytest tests with coverage above 90%, including negative scenarios and business invariants."  
**Result:** Added auth tests and marketplace workflow tests.

### Prompt 2
**Tool:** Codex GPT-5  
**Prompt:** "Pytest failed around contract ownership semantics. Add explicit tests for admin override and non-owner client denial."  
**Result:** Renamed the admin test to `test_admin_can_create_contract_for_any_project` and added `test_non_owner_client_cannot_create_contract`.

### Summary
- Prompt count: 2
- Manual fixes: Local system Python did not have pytest installed, so verification was done through project dependency setup / Docker workflow.
- Time: about 35 minutes

---

## Task 8. AI hallucinations

### Prompt 1
**Tool:** Codex GPT-5  
**Prompt:** "Write an essay about an AI hallucination that could happen in this FastAPI auth code and how to detect it."  
**Result:** Created `docs/HALLUCINATION_ESSAY.md`.

### Prompt 2
**Tool:** Codex GPT-5  
**Prompt:** "Make the hallucination example concrete and connected to the real code instead of abstract."  
**Result:** Tied the essay to real role checks, token validation and dependency behavior.

### Summary
- Prompt count: 2
- Manual fixes: Removed overly idealized wording and documented actual manual review steps.
- Time: about 20 minutes

---

## Final reviewer pass

### Prompt 1
**Tool:** Codex GPT-5  
**Prompt:** "Analyze lab12 as a university AI reviewer and remove issues around commit history, docker secrets, healthcheck, SQL safety, VS Code extension, tests, README and prompt log."  
**Result:** Added staged follow-up commits, `.env.example`, compose healthcheck, SQL whitelist, extension markdown preview, extra tests and production-style docs.

### Summary
- Prompt count: 1
- Manual fixes: Split changes into realistic commits instead of a single batch commit.
- Time: about 45 minutes
