# Stage 03 — Build Log

**Status:** initial slice created; full planned build remains in progress.  
**Date:** 2026-12-16.

## Objective

Create the first local, synthetic incident experience: deterministic file-arrival checks, read-only API, and a UI that makes evidence and uncertainty visible.

## Work performed

- Initialized a local Git repository on `main` after the initial sandboxed attempt was denied; the approved metadata operation created no remote. Nothing was pushed.
- Added root contributor instructions and `.gitignore`.
- Added Python domain types and deterministic arrival-deadline, duplicate-arrival, and non-empty checks.
- Added one fictional missing-settlement-file fixture with scheduler expectation and waiting-job evidence.
- Added FastAPI routes for health, incident summaries/detail, and in-memory approval simulation.
- Added React/TypeScript/Vite UI with incident list, rule status, source evidence links, dependencies, and read-only guidance.
- Added pinned frontend dependencies and a package lock; installed the pinned frontend and backend dependencies in the local workspace environment.
- Added optional operator-triggered OpenAI structured investigation. It is gated by server environment variables, sends only the synthetic fixture, and validates cited evidence IDs. The OpenAI API was not configured or called in this build.
- Approval decisions can be recorded for a demo proposal. The endpoint does not execute a job and its in-memory history resets on API restart.
- Synchronized README with implemented scope and local run commands.
- Kept database, authentication, live integrations, durable audit storage, and recovery execution out of this slice.

## Decisions applied from Stage 02

- Primary workflow is missing inbound settlement file.
- Primary persona is batch operations analyst.
- Demo deployment is local-only and uses invented data.
- No production mutation or command execution is exposed.

## Actual prompt and capabilities

- **User instruction:** “yes i checked phase 2 but if form your end if is there any change then do it and i give you my approval for the phase 3”.
- **Capabilities:** workspace inspection and file editing; web research for current Vite, React, TypeScript, FastAPI, Uvicorn, OpenAI SDK, and Structured Outputs; local Python/Node/Git version inventory.
- **Models:** GPT-6 for this Codex session. Exact reasoning-effort configuration was unavailable. No external model API was called.
- **Files:** root project guidance, README, ignore rules; Python domain/API/fixture/approval/investigation modules; React web client; dependency manifests and locks; optional environment template; this build log.

## Verification record

- Workspace listing confirmed the prior workspace was docs-only and not a Git repository. The initial `git init` and branch rename were denied under default `.git` permissions; the workspace-scoped metadata operations then succeeded with automatic review approval. Local root commit `bb02f9f` records this initial slice; the repository has no remote.
- Local tool inventory reported Python 3.14.10, Node 26.13.0, and Git 2.56.0.
- Installed pinned npm and Python dependencies after the restricted shell could not resolve package registries; the environment-approved installations succeeded, including the OpenAI SDK. The lock file records resolved Python packages.
- `npm run build` completed successfully after the UI's AI/approval additions (TypeScript project build and Vite production bundle, 20.44 kB CSS / 236.75 kB JS before gzip).
- Python `compileall` completed successfully after the API and optional AI service additions.
- Automated tests and live application runtime checks were not run in this build step. The frontend build and Python syntax compilation succeeded; API/frontend runtime behavior and model integration remain unverified.

## Known limitations

- Only one seeded incident is implemented; no file import or live connector exists.
- The API has no authentication and is intended for loopback local use only. Approval records are process-local and unauthenticated.
- AI is optional, explicitly triggered, and has no configured key/model in this workspace.
- Dependency relationships and impact are synthetic configured workflow context, not inferred enterprise impact.
- Automated test, AI evaluation, security review, and accessibility work remain for later lifecycle stages.

## Stage 05 — Review follow-up

- Reviewed the approval request validation and found that whitespace-only rationale passed the minimum-length check before being stored as an empty string. The API now trims rationale before Pydantic length validation; regression tests cover whitespace rejection and trimming valid input.
- Reviewed the AI investigation boundary: analysis is user-triggered, receives the curated synthetic fixture, requires evidence IDs for facts, rejects unknown IDs, and does not execute commands. The provider path remains unverified against a live model by design.
- Noted that the frontend imports Google Fonts from `fonts.googleapis.com`, creating a third-party browser request in the local demo. This remains a low-severity follow-up because it adds an external runtime dependency and makes the demo less self-contained.
- Backend verification after the fix: `..\\.venv\\Scripts\\python.exe -m pytest` from `backend/` — **26 passed** in 0.24 seconds on 2026-12-19. Frontend code was not changed or re-run for this review.
- No live model call or browser-level visual/accessibility review was performed.

## Stage 06 — Documentation follow-up

- Reworked the README to describe the implemented demo, setup, environment variables, API, test commands, data boundary, and unconfigured database/deployment state.
- Added a local user guide and 13 explained Mermaid diagrams covering current architecture and clearly marked future designs.
- Added lifecycle evidence index and status pages for stages 07 and 08. No screenshot was fabricated or added.
- Verification: `git diff --check` and Markdown link target inspection completed on 2026-12-22; no application code changed and no application tests were rerun.

## Stage 07 — Ship preparation

- Performed a local release-readiness review. No Git remote, license file, GitHub Actions workflow, or deployment target is configured; no push or deploy was performed.
- Targeted tracked-file scan found no common OpenAI project-key, GitHub token, or AWS access-key patterns. This was not a complete secret audit.
- Re-ran release checks: backend pytest **26 passed**; frontend Vitest **3 passed**; `npm run build` passed.
- Recorded required owner decisions and the unauthenticated/local-only limitation in `docs/07-SHIP/RELEASE_READINESS.md`.

## Stage 08 — Automation

- Added `.github/workflows/ci.yml` for backend pytest on Python 3.11 and 3.14 and frontend tests/build on Node.js 22.12.0. Jobs run for pushes, pull requests, and manual dispatch with read-only repository contents permission.
- The workflow has no secret requirements and no publish/deploy steps. GitHub-hosted execution remains unverified because this local repository has no remote.
- Local backend tests, frontend tests, and production build were run immediately before adding the workflow; the workflow commands match those passing local commands.
- Official action releases were checked via GitHub in this session; details and links are in `docs/08-AUTOMATE/AUTOMATION_REPORT.md`.

## Local demo connection troubleshooting

- After a desktop browser showed `ERR_CONNECTION_REFUSED` at `localhost:5173`, verified that the long-running servers started through the Codex command environment were not reachable from the desktop browser. Stopped those isolated sessions and added same-machine startup instructions to the user guide.
- User action required: start API and Vite in two terminals on the desktop host, then reload the local URL. The desktop browser could not be programmatically validated from this execution environment.

## Frontend alignment and theme follow-up

- **Date:** 2026-12-25. Exact change time is Not available.
- **User direction:** “which part is remaining and start making as soon as possible after that we have to deploy also”. This was treated as approval to implement the previously proposed alignment and theme work.
- **Work performed:** Fixed incident table column sizing/wrapping; added persistent light/dark theme control; replaced hardcoded overview values with API-derived open incidents, rule-derived pipeline health, an explicit “Not reported” failed-job value, and distinct evidence source count; added sidebar jumps to the current dependency/evidence sections; made refresh refetch API data; made the page date dynamic; improved empty/loading states.
- **Data boundary:** The API has no failed-job feed or pipeline list, so failed jobs are shown as “Not reported”; blocked-stage count stays in the actual pipeline dependency section. No chart or unsupported data was added.
- **Files changed:** `web/src/App.tsx`, `web/src/feature-styles.css`, `web/src/App.test.tsx`, and `README.md`.
- **Tests/build:** See the Stage 04 follow-up and Stage 05 review follow-up for actual results.
- **Deployment:** No deployment performed. No Git remote or hosting target is configured; current API remains unauthenticated and documented as local synthetic demo only.

## Dashboard plan correction

- **Date:** 2026-12-25.
- Restored the four requested KPI categories: open incidents, pipeline health, failed jobs, and evidence sources. The failed-job value is **Not reported** because the backend fixture/API contains no failed-job event. Blocked stages remain visible in the pipeline stage panel, where the actual dependency states are shown.
- Made the header date dynamic rather than leaving the fixture date frozen in the page heading.
- Latest verification: frontend tests **5 passed**; production build passed. Current command/browser loopback timed out after servers logged startup; see the Stage 04 report for the precise limit.

### Screenshot-guided visual follow-up — 2026-12-25

The user supplied three screenshots. They showed the app loaded and reported “API connected”, with small text, cramped incident columns, and a large empty split-pane region while scrolling. Increased type and spacing, widened the wide split view, stacked detail/list below 1450 px, kept the incident list sticky on wide screens, removed inert pagination/more controls, and used API priority. The screenshots are chat attachments and no post-change capture is available.

## OpenAI investigation troubleshooting — 2026-12-25

- **User-provided evidence:** The desktop dashboard rendered the deterministic incident summary, then displayed “AI investigation could not be completed.” Uvicorn access logs showed `POST /api/incidents/inc-20261216-001/investigate` returning 502 twice. Those access lines do not identify the provider failure.
- **Change:** Added server-side warning logs with only the exception class, optional HTTP status code, and optional provider request ID. The public API response remains generic; API keys, exception text, and request contents are not logged by this new diagnostic.
- **Files changed:** `backend/batchflow_sentinel/api.py`, this build log, and Stage 03/05 evidence records.
- **Verification:** Not run in this step. The user must restart the backend and click “Generate AI analysis” once to obtain the new diagnostic line. No provider request was made by Codex.

## OpenAI integration investigation — 2026-12-25

- **User prompt:** “Perform a complete investigation of the OpenAI integration” with requested configuration tracing, safe error diagnostics, minimal fixes, frontend connection states, validation, and Stage 03/04 evidence updates.
- **Finding before edits:** The 502 passed the backend route and configuration-presence check (missing key/model returns 503), then failed in provider invocation, structured parsing, or evidence validation. The exact upstream cause remains unconfirmed because earlier handling discarded provider details. This Codex process had no `OPENAI_API_KEY`/`OPENAI_MODEL`, no `backend/.env` exists, and its localhost server was not reachable; this does not reveal the user's separate VS Code process. The app reads process environment variables and does not load `.env`.
- **Inspection:** The backend uses `OPENAI_API_KEY` and `OPENAI_MODEL`; installed SDK is `openai==3.70.0`; code calls `client.responses.parse` with a Pydantic schema. `gpt-4o-mini` supports Responses structured output and had not shut down on 2026-12-25; official deprecation date is 2027-01-14.
- **Changes:** Added redacted server warning diagnostics (exception type, HTTP status, error code, request ID, safe/truncated message, model, and key-presence boolean). API health distinguishes configuration from not-checked/connected/failed/unavailable status. Frontend displays those backend states and updates them after user-triggered requests. README clarifies environment configuration and diagnostics.
- **Files:** `backend/batchflow_sentinel/api.py`, `backend/tests/test_api.py`, `web/src/App.tsx`, `web/src/App.test.tsx`, `web/src/feature-styles.css`, `README.md`, Stage 03/04 evidence, and Stage 04 test report.
- **Provider validation:** No real OpenAI request could be run from this Codex process because it has no key and cannot reach the user's local server. The provider failure's exact code/message and successful real-response rendering remain pending a restart and user-triggered request in the user's VS Code session.

### `.env` support and live provider result — 2026-12-25

- **User update:** User created `backend/.env` with the key and model. Its contents were not displayed or copied into logs. Git ignore rules cover both `.env` locations.
- **Configuration finding:** The safe check after adding `.env` loading reported `api_key_present=True`, model `gpt-4.1-mini`, and initial status `not_checked`.
- **Change:** Backend now reads only `OPENAI_API_KEY` and `OPENAI_MODEL` from root `.env` and `backend/.env`; process environment values keep precedence. A small restricted parser avoids a new dependency. README and `.env.example` describe the local setup.
- **Actual root cause:** A live call to OpenAI returned `RateLimitError`, HTTP 429, code `credit_balance_exhausted`, message “You have no credits remaining.” The live incident endpoint returned its expected generic 502 and emitted a redacted diagnostic with that same provider cause. This is an OpenAI account billing/credit limit; no code or model-format fix can add credits.
- **End-to-end limit:** No successful AI response or rendered AI report was possible while OpenAI had no credits. After credits are available, one real investigation call should verify success and update the frontend status.
- **Latest verification:** Backend pytest **27 passed in 0.25s**; frontend Vitest **6 passed in 4.89s**; `npm run build` **passed** (Vite 8.4.4, 343 ms). No key was printed.

## Gemini-only provider setup — 2026-12-26

- **User prompt:** “then work on .env file remove every single file related to openai and add the gemini api key setup then i add the api key”. This superseded the earlier request to keep both providers.
- **Decision:** The active application now supports Gemini only. Historical evidence of the former OpenAI implementation and actual credit exhaustion is retained as historical fact; active source, configuration, and dependency files no longer include OpenAI.
- **Changes:** Replaced the OpenAI investigation adapter with the official `google-genai` SDK and Gemini Interactions structured JSON request. Preserved the synthetic evidence bundle, grounded fact citations, deterministic incident display, generic public errors, redacted diagnostics, and explicit no-fallback behavior. Added a 20-second timeout and single-attempt retry setting. Health and UI distinguish configuration from an actual successful investigation.
- **Configuration:** `backend/.env.example` and ignored local `backend/.env` use `AI_PROVIDER=gemini`, blank `GEMINI_API_KEY`, and `GEMINI_MODEL=gemini-3.8-flash`. The local `.env` was replaced without reading or printing its former content; the Gemini key is blank for the user to supply.
- **Files changed:** Backend Gemini adapter/API/tests/lock files, `README.md`, `AGENTS.md`, frontend status/tests, architecture/user docs, and evidence records.
- **Provider call:** Not run. No Gemini key is present, so no successful connectivity or AI response is claimed.
- **Model/reasoning/tokens:** Not available for this task.

## Gemini timeout and provider availability diagnosis — 2026-12-26

- **User update:** User said the Gemini key is in `.env` and asked to continue and resolve the AI error. The key value was not displayed. A safe check confirmed `AI_PROVIDER=gemini`, key present, and model `gemini-3.8-flash`.
- **Credential/model check:** A real authenticated Gemini model-list request succeeded and returned 34 model entries; the configured model was visible. This confirms the key is accepted for model listing and the model name is exposed by the account.
- **Network/provider checks:** DNS for Google's API host resolved and an unauthenticated HTTPS GET returned HTTP 404 (host reachable). A real `client.interactions.create` request timed out first at the former 20-second limit and again at 60 seconds, with no HTTP status or request ID. A separate minimal real `models.generate_content` request returned Google SDK `ServerError` code 503 with a high-demand/temporary-load message. No incident result was produced.
- **Code changes:** Increased the Interactions request/client timeout to 60 seconds. Public API errors now provide safe categories for timeouts, connection failures, invalid credentials, quota/rate limits, and provider outages. Google Gen AI `ServerError.code` is now interpreted as an HTTP status for the public outage guidance. Logs remain redacted and retain provider diagnostics. No provider or model fallback was introduced.
- **Tests:** Backend pytest **34 passed in 0.25s**. Frontend Vitest **6 passed** and production build passed (Vite 8.4.4; CSS 36.65 kB, JS 239.02 kB before gzip). The integration tests use test doubles; these results do not claim a successful live AI response.
- **Current limitation:** The key is present and the configured model is listed, but Google returned a 503 high-demand error on the direct generation check and the Interactions call timed out. This is not a missing-key or invalid-model configuration result. Retry the user-triggered investigation when Gemini service capacity recovers; do not mark AI connected until that succeeds.
- **Model/reasoning/tokens:** Not available for this task.

## Localhost check — 2026-12-26

- Started the API on `127.0.0.1:8000` and Vite on `127.0.0.1:5173` in the Codex command environment; both printed ready messages. The user's Chrome and a separate PowerShell HTTP client could not reach those isolated loopback listeners and timed out; both tool-managed server processes were stopped afterward.
- Verified the API routes in-process with FastAPI `TestClient`: `/api/health` **200**, status `ok`, provider `gemini`, configured `true`, connection status `not_checked`; `/api/incidents` **200**, one synthetic incident.
- The health route confirms the local API code is responding; it does not make an AI provider request. Real Gemini connectivity remains unconfirmed (prior real provider checks found high demand/timeout).
- **Local run commands for the user's VS Code terminal:** start Uvicorn from the repository root, then start Vite from `web/`; browse to `http://127.0.0.1:5173/` and check `http://127.0.0.1:8000/api/health`.

## Bounded Gemini timeout and provider error refinement — 2026-12-26

- **User approval:** User approved a bounded configurable timeout, actionable safe provider errors, and tests; requested no unrelated frontend changes.
- **Implementation:** Added server-side `GEMINI_TIMEOUT_SECONDS` with a 60-second default and accepted integer range 10–120. Both SDK client timeout (milliseconds) and Interactions per-call timeout (seconds) use the same setting. Invalid settings fail with safe configuration guidance. The SDK is configured for one attempt; there is no indefinite retry or model/provider fallback.
- **Error handling:** Timeout guidance now describes provider latency rather than telling users the API server connection is broken. HTTP 503/504 guidance identifies temporary provider unavailability/deadline exhaustion. Google SDK integer `code` values are normalized into the logged HTTP status field. Secrets remain redacted and provider exception details remain server-side.
- **Actual investigation test:** With the key present and `gemini-3.8-flash`, a real POST to `/api/incidents/inc-20261216-001/investigate` returned **502** because Gemini returned **503 `service_unavailable`**, with its message stating the model was under high demand. Health then reported AI connection `failed`. No AI report was returned or fabricated.
- **Diagnosis evidence:** Authenticated model listing succeeded (34 entries; configured model present). Minimal GenerateContent returned provider **504** `Deadline expired`. System prompt is 435 characters and serialized incident evidence is 2,136 bytes (two evidence IDs), so the payload is not large. SDK version is `google-genai==3.12.0`. The failure occurs during provider generation/availability, after request connectivity and model/key validation.
- **Files:** `backend/batchflow_sentinel/investigation.py`, `backend/batchflow_sentinel/api.py`, backend investigation/API tests, `.env.example`, `README.md`, this log, Stage 04 test report, and Stage 03/04 evidence.
- **Model/reasoning/tokens:** Codex model and reasoning effort Not available; token usage Not available.

- **Final backend rerun:** `..\.venv\Scripts\python.exe -m pytest backend/tests -q` — **42 passed in 0.22s** after the complete timeout/error changes. No frontend source was changed in this follow-up.

## Latest Gemini retry — 2026-12-26

- Re-ran the real incident endpoint after the bounded-timeout changes. It returned HTTP **502** after the 60-second client timeout with `APITimeoutError`, no provider HTTP status, and no request ID. The updated public response was: “Gemini did not finish within the configured timeout. The provider may be under load; retry later.” No AI report was returned.
- This confirms current Gemini generation latency remains the blocker. Earlier minimal request and incident tests returned provider 504/503; the latest request did not receive an HTTP response before timeout.

## Gemini retry optimization — 2026-12-27

- Added `GEMINI_MAX_RETRIES` (0–2, default 2) and bounded exponential backoff at 1s then 2s for connection/timeouts, HTTP 408, and temporary 5xx. Quota, authentication, invalid-model, and other 4xx errors are not retried; a 429 is retried only when it clearly indicates temporary throttling rather than quota exhaustion.
- SDK retries remain one attempt so the application owns the retry bound. Deterministic incident facts/evidence remain available.
- Safe configuration inspection resolved `backend/.env` to `gemini-3.5-flash-lite`; current shell has no model override. Existing local key was not read or changed.
- Live diagnostic blocked by DNS (`APIConnectionError`, `[Errno 11001] getaddrinfo failed`): no HTTP statuses or provider responses. Minimal call took 1,000ms; incident call took 3,057ms including backoff. No AI success claimed.
- README and environment example updated. Automated results are in `CODEX_EVIDENCE/04_TEST/EVIDENCE.md`.
