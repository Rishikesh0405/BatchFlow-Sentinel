# Technical audit

## Architecture found

- **Frontend:** React + TypeScript + Vite, primarily one `web/src/App.tsx` component with CSS files. API base URL is configurable by `VITE_API_BASE_URL`; default is localhost.
- **Backend:** FastAPI routes in `backend/batchflow_sentinel/api.py`; framework-independent dataclasses/rules in `domain.py`; immutable synthetic fixture in `fixtures.py`; Gemini adapter and output schema in `investigation.py`; approval simulation in `approvals.py`.
- **Database design:** None implemented. No database package, migration, repository layer, or persistence. Approvals live in a module-level Python list.
- **API routes:** `GET /api/health`, `GET /api/incidents`, `GET /api/incidents/{incident_id}`, `POST /api/incidents/{incident_id}/investigate`, and `POST /api/incidents/{incident_id}/approval`.
- **Dependencies:** FastAPI, Google Gen AI SDK, Uvicorn; pytest for tests. Frontend dependency tree is lockfile-backed. No new dependency was added during this audit.
- **CI:** `.github/workflows/ci.yml` runs backend tests on a Python matrix and frontend tests/build. No configured Git remote or hosted run exists.

## Strengths

- Domain rule evaluation is independent of FastAPI and UI concerns.
- Domain dataclasses reject naive datetimes; JSON timestamps normalize to UTC.
- Rule results have stable IDs and evidence IDs.
- AI is explicitly user-triggered and receives the synthetic fixture only; storage is disabled in the request.
- Structured response parsing is strict (`extra="forbid"`); unknown evidence IDs and uncited facts are rejected.
- Provider retry count is bounded to two retries, and provider timeout is configurable and bounded.
- API error output is categorized and diagnostics redact the configured key and common key patterns.

## Technical gaps and risks

1. `get_incident_detail` is coupled directly to module constants; there is no repository/source abstraction. This is appropriate for MVP simplicity but blocks real source integration.
2. `POST /approval` stores a simulation in global process memory. It is not durable, multi-worker-safe, authenticated, or an execution workflow.
3. No idempotency key, pagination, filtering, event ingestion schema, request correlation middleware, or rate limiting exists.
4. AI fact-reference validation checks reference membership only. It does not check semantic entailment, whether a cited ID relates to the claim, or whether the free-text summary is evidence-supported.
5. A 60-second per-attempt timeout plus up to two retries and 1s/2s backoff can make the API request take roughly three timeouts plus 3 seconds (about 183 seconds at defaults). The frontend has no `AbortController` or request timeout, so the user can wait for the full backend retry window.
6. AI health distinguishes configured/not checked/connected/failed, but “connected” is only established after a successful investigation; the endpoint does not perform a standalone readiness check.
7. Environment loading is a minimal custom `.env` parser. It is scoped to approved variable names and process env wins; advanced dotenv syntax is not supported.
8. The frontend fetch helper flow is embedded in the component and lacks request cancellation, centralized response parsing, and explicit timeout behavior.
9. No API schema/client generation or contract tests run across frontend and backend.

## Build/run and delivery

README contains local Windows/PowerShell installation commands and API URLs. The frontend production build passed in this audit. Local app listeners on 8000/5173 were absent and the audit execution environment did not bring them up; therefore live localhost behavior was not validated here. The user-provided screenshot separately supports one successful Gemini-rendered UI result.

Git contains 9 commits at the current `HEAD`, but `git remote -v` is empty and the worktree has many modified/untracked files. This means current workspace changes are not represented by the existing commit history. No license file exists. No Docker/deployment runtime configuration is present; a target-neutral deployment proposal is documented.

## Recommended technical order

1. Keep local-only boundary; choose private preview vs public release. Add authentication/authorization before any shared deployment.
2. Add a service/repository boundary only when a real source is approved; do not add a database just for architectural appearance.
3. Add lifecycle persistence and audit actor identity only after access, retention, and write semantics are decided.
4. Add end-to-end request tests for API/UI contract and an explicit timeout/cancellation experience.
5. Add AI semantic-evaluation cases that test unsupported claims, relevant citations, contradictory/missing evidence, and malformed responses.
6. Push to an owner-selected remote and observe an actual hosted CI run before claiming CI validation.
