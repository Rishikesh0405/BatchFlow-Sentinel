# Stage 04 — Test Report

**Date:** 2026-12-19
**Status:** automated backend and frontend tests pass; frontend production build passes.

## Objective

Verify the deterministic incident rules, API contracts and safety boundaries, provider evidence checks, and core incident-desk interactions using synthetic fixtures only.

## Test coverage added

### Backend — pytest

- File expectation before and after its deadline.
- Arrival exactly at the deadline, late arrival, unrelated filename, duplicate arrival, empty file, missing size, and timezone equivalence.
- Rejection of timezone-naive evidence timestamps.
- Health, incident list/detail, unknown incident, CORS preflight for approval POST, approval validation/history, and no-executor field.
- Investigation endpoint behavior when provider configuration is missing, on an explicitly requested analysis, and when the provider fails.
- Evidence-reference validation: facts require citations and unknown IDs are rejected.
- Mocked provider request confirms only curated synthetic incident evidence is serialized; no network call is made.

### Frontend — Vitest and React Testing Library

- Incident facts and unknown cause render from the API response.
- AI action remains disabled when the API says no provider is configured and only sends a POST after the user clicks the analysis button.
- Approval requires a rationale, records the demo decision, and communicates that no job ran.

## Commands and results

Environment: Python 3.14.10, pytest 9.2.0, Node 26.13.0, Vite 8.4.4, Vitest 5.1.2.

| Command | Result |
|---|---|
| `.\.venv\Scripts\python.exe -m pytest` | **24 passed** in 0.18 seconds |
| `npm test` | **1 test file, 3 tests passed** in 3.63 seconds |
| `npm run build` | **Passed**; TypeScript project build and Vite production bundle completed |

Tests use synthetic data. OpenAI behavior is mocked; no API key or external model call was used. No browser-level end-to-end run or manual accessibility evaluation was performed.

## Actual prompt and capabilities

- **User prompt:** “i go through it with you given code and files it looks perfect and every code have their dependencies so we can move forward to next stage 4”
- **Capabilities used:** workspace inspection and edits; current official documentation lookup for FastAPI/Starlette testing and Vitest/React Testing Library; local pytest, Vitest, TypeScript, and Vite commands.
- **Model:** GPT-6 for this Codex session. Exact reasoning-effort configuration was unavailable. No external model was called.
- **Human decision:** user approved entering Stage 04.

## Remaining test gaps

- Browser-level E2E journey with Playwright.
- Manual keyboard, screen-reader, contrast, and responsive checks.
- Live model compatibility and quality evaluation (requires explicit provider configuration and is intentionally not part of this automated suite).
- Persistence, authentication, multi-user authorization, and production integration tests are out of current MVP scope.

## Frontend UI follow-up

**Date:** 2026-12-25. Exact run timezone is Not available.

- Added UI tests for API-derived dashboard values, theme persistence, and refresh without page reload.
- First run: `npm test` — 3 passed, 2 failed because test selectors did not account for duplicated metric values and the refresh icon in the accessible name. Test selectors/setup were corrected.
- Final run: `npm test` — **1 test file, 5 tests passed** (Vitest 5.1.2; duration 4.44 seconds; start time 13:26:06 as printed by Vitest, timezone Not available).
- Final `npm run build` — **passed**; TypeScript and Vite completed in 338 ms; output included 28.80 kB CSS and 238.33 kB JS before gzip (Vite 8.4.4).
- No browser E2E or manual responsive/accessibility inspection was completed. The desktop browser could not reach the isolated local Vite server (`ERR_CONNECTION_TIMED_OUT`); no screenshot was captured.
- A later attempt started Vite and Uvicorn in separate Codex command sessions, but HTTP requests from the other command session and desktop browser timed out. This confirms an execution-environment loopback isolation issue; it does not establish an application request failure. The servers were stopped after the check.
- After aligning the KPI contract with the plan (`FAILED JOBS` instead of a dashboard blocked-stage card), an assertion still queried the removed label and failed once. The test was corrected. Latest `npm test`: **1 file, 5 passed** (Vitest printed 13:49:31; 3.52 seconds; timezone Not available). Latest `npm run build`: **passed**; Vite 8.4.4, 212 ms, CSS 36.48 kB and JS 238.33 kB before gzip.

### Screenshot-guided visual follow-up — 2026-12-25

- Latest `npm test`: **1 file, 5 passed** (Vitest printed 13:49:31; 3.52 seconds; timezone Not available).
- Latest `npm run build`: **passed** (Vite 8.4.4; 212 ms; CSS 36.48 kB, JS 238.33 kB before gzip).
- The user supplied screenshots showing their app loaded and API connected. The earlier timeout occurred only on the Codex command/browser path. These captures predate the latest polish and are not stored in the repository.
- No post-change screenshot or manual accessibility review is available.

### OpenAI integration diagnostics and status — 2026-12-25

- **Prompt:** User requested full OpenAI configuration/request investigation, safe error reporting, truthful connection statuses, and validation. They explicitly prohibited exposing the API key.
- **Backend tests:** From `backend/`, `..\.venv\Scripts\python.exe -m pytest` — **26 passed in 0.28s** on Python 3.14.10 / pytest 9.2.0. Added coverage for status transitions and secret-redacted diagnostic fields.
- **Frontend tests:** From `web/`, `npm test -- --run` — **1 file, 6 tests passed**; Vitest 5.1.2, 4.65s. Added checks for unavailable, connected after successful response, and failed request states.
- **Production build:** From `web/`, `npm run build` — **passed**; TypeScript and Vite 8.4.4, 346 ms; CSS 36.65 kB and JS 238.91 kB before gzip.
- **Live provider:** Not run. This Codex process had no OpenAI environment variables and could not reach the user's local backend. No real response or live frontend rendering is claimed. The provider diagnostic and end-to-end validation require restarting the user's backend and making one user-triggered request.
- **Security test:** The mocked backend test confirms the API key value is absent from the public response and captured logs. Provider error text is truncated and redacted; no request payload or authorization header is logged.

### Live OpenAI failure diagnosis and `.env` loader — 2026-12-25

- **User update:** `backend/.env` was created. Codex checked its existence without reading or printing contents.
- **Configuration validation:** Importing the API safely reported configured `True`, key present `True`, `ai_connection_status=not_checked`, model `gpt-4.1-mini`.
- **Live provider call:** OpenAI returned HTTP **429**, `RateLimitError`, error code `credit_balance_exhausted`, message “You have no credits remaining.” The API endpoint returned HTTP **502** with its generic public detail and logged the redacted provider diagnostic. This is the confirmed cause; account credits/billing must be resolved before a success test can pass.
- **Latest automated results after `.env` changes:** backend pytest **27 passed in 0.25s**; frontend Vitest **6 passed in 4.89s**; production build **passed** (Vite 8.4.4, 343 ms).
- **Remaining validation:** The API cannot return a real investigation while the provider account has no credits. No successful live report/UI display is claimed.

## Gemini-only provider setup — 2026-12-26

- **User prompt:** Switch `.env` setup to Gemini, remove active OpenAI setup, and leave the key for the user to add.
- **Backend:** `..\.venv\Scripts\python.exe -m pytest backend/tests -q` from repository root — **32 passed in 0.21s**. Coverage includes Gemini selection, missing credentials, structured success with a fake SDK client, invalid JSON, evidence validation, redaction, and mocked 401/429/503 provider failures. Test doubles do not establish live connectivity.
- **Frontend:** `npm test -- --run` from `web/` — **1 file, 6 tests passed**.
- **Build:** `npm run build` from `web/` — **passed**; TypeScript and Vite 8.4.4 completed (CSS 36.65 kB, JS 239.02 kB before gzip).
- **Dependency cleanup:** Removed `openai` and `jiter` from the project virtual environment and updated Python lock files for Google Gen AI.
- **Live connectivity:** Not run because `backend/.env` has a blank `GEMINI_API_KEY` for the user to fill. No Gemini success is claimed. Restart the backend after adding the key, then a user-triggered request can confirm real provider connectivity and UI rendering.
- **Secret handling:** The local `.env` was replaced without reading or printing its previous contents.
- **Model/reasoning/tokens:** Not available for this task.

## Gemini live error follow-up — 2026-12-26

- **Configuration check:** `AI_PROVIDER=gemini`, key present (value not emitted), `GEMINI_MODEL=gemini-3.8-flash`.
- **Real requests:** Authenticated model listing succeeded and included the configured model. A real Interactions investigation timed out at both the former 20-second limit and the revised 60-second limit, without an HTTP status/request ID. A separate minimal GenerateContent request returned SDK `ServerError` code **503** with a provider message indicating current high demand. No actual AI investigation response was received.
- **Network check:** Google API host DNS resolved; unauthenticated HTTPS GET reached the host and returned **404**, confirming host reachability.
- **Code/tests:** Increased Interactions timeout to 60 seconds and added safe actionable response messages for timeout, connection, credential, quota, and provider-outage errors. Backend **34 passed in 0.25s**; frontend **6 passed**; production build passed. No secret appeared in output.
- **Conclusion:** Current observed failure is Gemini service availability/latency, not missing credentials or an unrecognized model. Live AI remains unverified; frontend must continue to show failed/not connected until an investigation succeeds.
- **Model/reasoning/tokens:** Not available for this task.

## Local API health check — 2026-12-26

- FastAPI TestClient check: `GET /api/health` returned **200** and `status=ok`, Gemini configured true, connection `not_checked`; `GET /api/incidents` returned **200** with one fixture incident.
- Host-visible check: Codex-managed Uvicorn/Vite showed startup-ready messages, but PowerShell and Chrome could not reach their loopback listeners in this execution environment (`ERR_CONNECTION_TIMED_OUT`). Tool-managed servers were stopped. This is an environment visibility limit; no claim is made that the desktop browser rendered the app.
- API health is not an AI connectivity check. Gemini remains unverified; prior real requests timed out / returned provider 503.

## Bounded Gemini timeout and live endpoint test — 2026-12-26

- **Code:** Added `GEMINI_TIMEOUT_SECONDS` (default 60; whole values 10–120); both SDK and per-call timeouts use it. Kept retry attempts bounded to one. Added safe 503/504 and timeout messages, normalized Google SDK integer status codes, and tested invalid timeout values.
- **Unit/API tests:** `..\.venv\Scripts\python.exe -m pytest backend/tests -q` — **42 passed in 0.36s**.
- **Real connectivity checks:** Authenticated model listing succeeded; configured `gemini-3.8-flash` was present. Minimal generation returned provider **504 Deadline expired**. The real incident endpoint, with only the synthetic fixture, returned HTTP **502** and logged upstream **503 `service_unavailable`** (“currently experiencing high demand”). Public response was safe and health status became `failed`.
- **Payload:** Prompt 435 characters; evidence bundle 2,136 bytes with 2 evidence IDs. Not large enough to explain the timeout.
- **Conclusion:** Model/key validation and initial connectivity succeed. The current failure is provider generation capacity/latency, not missing configuration or oversized evidence. No AI response or connection success is claimed.
- **Frontend:** No frontend component changed. Deterministic incident output remains available.
- **Model/reasoning/tokens:** Not available.

- **Final backend rerun:** `..\.venv\Scripts\python.exe -m pytest backend/tests -q` — **42 passed in 0.22s**. No frontend source changed in this follow-up, so no frontend test/build was needed for these changes.

## Latest Gemini retry — 2026-12-26

- Real incident endpoint after approved changes: HTTP **502** after the bounded 60-second timeout, `APITimeoutError`, no provider status/request ID. Updated safe UI/API detail identified provider latency. No AI output returned. Gemini remains not connected until a real investigation succeeds.

## Gemini retry and connectivity validation — 2026-12-27

- Backend automated tests: `..\.venv\Scripts\python.exe -m pytest tests -q` from `backend` — **52 passed in 0.28s**.
- Added coverage for bounded retries, exponential delays, timeout and 503 retry, non-retry of quota and invalid-model errors, and safe invalid-setting output.
- Live model listing, minimal prompt, and incident investigation could not reach Gemini because DNS lookup failed. Both attempted prompts raised `APIConnectionError` before an HTTP response; no provider status or AI response is available.
- Deterministic incident output remains available. No frontend code changed.

## User-provided successful Gemini response — 2026-12-27

- User supplied an incident desk screenshot displaying a rendered Gemini structured analysis for `gemini-3.5-flash-lite` and `Evidence references validated`.
- This confirms a successful analysis response reached the app UI. The screenshot does not include the exact HTTP status or elapsed time; those remain unrecorded.

## Overall project check — 2026-12-27

- Backend tests: **52 passed**; frontend tests: **6 passed**; production build: **passed**.
- No listener was found on ports 8000 or 5173 and a start attempt did not expose either service. Live HTTP health/page requests therefore remain unverified here; API route behavior is covered by automated tests.
- User screenshot separately confirms one successful Gemini UI analysis; this does not establish runtime readiness for all processes or exact API latency.
