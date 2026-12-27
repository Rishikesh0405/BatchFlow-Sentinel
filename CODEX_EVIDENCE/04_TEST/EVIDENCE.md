# Stage 04 — Test Evidence

## Actual prompt and response

- **Recorded user prompt:** “i go through it with you given code and files it looks perfect and every code have their dependencies so we can move forward to next stage 4”. Source: [`TEST_REPORT.md`](../../docs/04-TEST/TEST_REPORT.md).
- **Relevant output:** Tests were added for deterministic rules, API contracts, evidence citation checks, provider failure/configuration behavior, and the incident UI’s AI/approval interactions. Coverage details are in the test report.
- **Human decision:** User approved entering Stage 04, according to the report.

## Metadata and capabilities

- **Date:** 2026-12-19 (report date). Exact time is Not available.
- **Model:** Existing report records GPT-6; exact reasoning effort is Not available. No external model was called.
- **Token usage:** Not available.
- **Capabilities/tools:** Workspace inspection/edits, official documentation research, pytest, Vitest, TypeScript, and Vite commands, as recorded in the report.

## Actual recorded test results

| Command | Recorded result |
|---|---|
| `\.\.venv\Scripts\python.exe -m pytest` | 24 passed in 0.18 seconds |
| `npm test` | 1 test file, 3 tests passed in 3.63 seconds |
| `npm run build` | Passed; TypeScript project build and Vite production bundle completed |

Environment and date are given in [`TEST_REPORT.md`](../../docs/04-TEST/TEST_REPORT.md). The Stage 05 report later records 26 backend tests after a regression fix; that is a later result, not a replacement for this Stage 04 run. No browser E2E or manual accessibility evaluation was recorded.

## Files and supporting evidence

- **Primary record:** [`TEST_REPORT.md`](../../docs/04-TEST/TEST_REPORT.md), `web/src/App.test.tsx`, and backend tests.
- **Screenshots:** Not available in the repository.

## Frontend follow-up — 2026-12-25

- **Prompt:** “which part is remaining and start making as soon as possible after that we have to deploy also”.
- **Changed test file:** `web/src/App.test.tsx`.
- **Actual results:** Initial test attempts had 3 passed and 2 failed due test selector assumptions; after correcting selectors and clearing local storage between tests, final `npm test` passed: 1 file, 5 tests, 4.44 seconds (Vitest printed start time 13:26:06; timezone Not available). Final `npm run build` passed; Vite 8.4.4 completed in 338 ms with CSS 28.80 kB and JS 238.33 kB before gzip.
- **Model/reasoning/tokens:** GPT-6 session label; reasoning effort and token usage Not available.
- **Browser evidence:** Not available; local browser attempt showed `ERR_CONNECTION_TIMED_OUT`. No visual or manual accessibility result is claimed.
- **Connection check:** Vite and Uvicorn logged successful startup in separate command sessions, but HTTP requests from another command session and the desktop browser timed out. This is recorded as command/browser loopback isolation, not as an API defect. Both processes were stopped.

## Dashboard plan correction — 2026-12-25

- **Prompt:** “make it professional and check the error and the dashboard should be worked as per our plan”.
- **Test change:** Confirms the dashboard shows the planned failed-job KPI as “Not reported” while pipeline stage counts remain in the actual dependency view.
- **Actual result:** Latest `npm test` passed, 1 file / 5 tests, 3.17 seconds (Vitest printed 13:32:49; timezone Not available). Latest production build passed; CSS 28.87 kB, JS 238.48 kB before gzip.
- **Error finding:** `127.0.0.1:5173` and `:8000` timed out from the browser/other command session despite server startup messages. This is consistent with execution-environment loopback isolation; the app’s HTTP routes could not be verified through that path.


## Screenshot-guided visual follow-up — 2026-12-25

- **Prompt:** “yes i check  it but UI is still not that much clean and attractive make it and add it”. Three screenshots were attached.
- **Observation:** App loaded and API status was connected. Screenshots exposed small typography and tight table columns.
- **Final checks:** `npm test` passed 1 file / 5 tests (3.52 seconds; Vitest printed 13:49:31; timezone Not available). `npm run build` passed (Vite 8.4.4, 212 ms; CSS 36.48 kB, JS 238.33 kB before gzip).
- **Evidence handling:** Images remain chat attachments, not repository files. No post-change screenshot or manual accessibility result is claimed.

## OpenAI integration diagnostic/status tests — 2026-12-25

- **User prompt:** Complete OpenAI integration investigation and validation; do not expose or request the API key.
- **Changed tests:** `backend/tests/test_api.py` covers connection-state transitions, safe diagnostic fields, and secret redaction. `web/src/App.test.tsx` covers unavailable, connected after a successful investigation response, and failed-request status.
- **Actual results:** `..\.venv\Scripts\python.exe -m pytest` from `backend/`: **26 passed in 0.28s**. `npm test -- --run` from `web/`: **6 passed**. `npm run build` from `web/`: **passed**, TypeScript + Vite 8.4.4 in 346 ms.
- **Live provider check:** Not available; Codex had no key in its process and could not connect to the user's local backend. The exact OpenAI 502 cause, real response, and live display remain unverified. No credentials were printed or sent by Codex.
- **Model/reasoning/tokens:** Codex session model label and reasoning effort unavailable in repository metadata; token use Not available.

### Live provider result — 2026-12-25

- A safe config check confirmed only `api_key_present=True` and model `gpt-4.1-mini`; no key value was emitted.
- A real OpenAI call returned **429**, `RateLimitError`, `credit_balance_exhausted`, “You have no credits remaining.” The live incident API returned generic **502** and logged the redacted details.
- This confirms account credits/billing as the current root cause. Backend tests now **27 passed**; frontend tests **6 passed**; production build **passed** after adding `.env` support.
- A successful live response and frontend-rendered report remain unverified until the account has credits.

## Gemini-only provider test results — 2026-12-26

- **Commands/results:** Backend `..\.venv\Scripts\python.exe -m pytest backend/tests -q` — 32 passed in 0.21s. Frontend `npm test -- --run` — 1 file, 6 tests passed. `npm run build` — passed with TypeScript and Vite 8.4.4; CSS 36.65 kB and JS 239.02 kB before gzip.
- **Coverage:** Gemini selection, missing configuration, structured response parsing, citation validation, safe diagnostics/redaction, and mocked invalid-credential/quota/provider failures. Provider responses in tests are synthetic test doubles.
- **Live provider:** Not run. Local `GEMINI_API_KEY` is blank by design, pending user setup. No provider success is claimed.
- **Dependency:** OpenAI SDK and `jiter` removed from the project virtual environment; lock files updated for Google Gen AI.
- **Model/reasoning/tokens:** Not available for this task.

## Gemini live error follow-up — 2026-12-26

- Authenticated model listing: successful; configured model visible. No key value printed.
- Real Interactions request: timed out at 20 seconds and 60 seconds, with no HTTP status or request ID.
- Separate minimal generation request: Google SDK `ServerError` code 503, provider message indicated high demand. DNS resolved and HTTPS host check returned 404, so the API host was reachable.
- After the code update, backend tests: 34 passed in 0.25s; frontend tests: 6 passed; Vite production build: passed. No live incident investigation response is claimed.

## Localhost check — 2026-12-26

- FastAPI TestClient: `/api/health` returned HTTP 200 (`ok`, Gemini configured, connection `not_checked`); `/api/incidents` returned HTTP 200 with one synthetic incident.
- Codex-managed Uvicorn and Vite started, but host PowerShell/Chrome loopback requests timed out because the managed listeners were isolated. Those servers were stopped. The user's VS Code terminal should run the documented commands to expose services to their browser.
- Health success does not prove Gemini AI success; real provider requests remain unverified due Google timeout/503.

## Bounded timeout and actual Gemini incident test — 2026-12-26

- SDK version 3.12.0. Authenticated model listing succeeded and included `gemini-3.8-flash`.
- Minimal real generation: provider 504 Deadline expired. Real incident endpoint after changes: HTTP 502, upstream 503 `service_unavailable`; health AI state `failed`. No report returned.
- Prompt size 435 characters; evidence payload 2,136 bytes. The request reaches Gemini and fails during generation/availability.
- New bounded timeout setting: 10–120 seconds, default 60; no indefinite retries. Error response distinguishes timeout and provider outage safely.
- Backend tests: 42 passed in 0.36s. No unrelated frontend changes.

- Final backend rerun: 42 passed in 0.22s. No frontend source change in this follow-up.

- Latest actual endpoint retry: 502 after 60 seconds, `APITimeoutError`, no upstream status/request ID; no report returned.

## Gemini retry policy and live diagnostic — 2026-12-27

- **User approval:** User approved implementing bounded retries and attempting real Gemini calls. No API key value was displayed.
- **Automated test:** From `backend`, `..\.venv\Scripts\python.exe -m pytest tests -q` — **52 passed in 0.28s**.
- **Coverage added:** Retry count validation (0–2); transient timeout retry; 503 exhaustion after initial attempt plus two retries with 1s/2s backoff; quota 429 and invalid-model 400 are not retried; `.env` loader accepts the retry setting; API safely reports invalid retry configuration.
- **Live model list:** Could not refresh because DNS lookup failed before an HTTP response. An earlier authenticated listing in this conversation included Flash-Lite.
- **Live minimal request:** `gemini-3.5-flash-lite`, `APIConnectionError`, `[Errno 11001] getaddrinfo failed`, no HTTP status, elapsed **1,000ms**.
- **Live incident investigation:** Same model, complete synthetic evidence, and bounded retry policy. `APIConnectionError`, no HTTP status, elapsed **3,057ms** including backoff. No structured AI response.
- **Prompt/settings:** 435-character system instruction; 2,136-byte evidence JSON; two evidence IDs; SDK `google-genai 3.12.0`; timeout 60s; maximum retries 2. No explicit generation/thinking setting.
- **Model/reasoning/tokens:** Resolved model `gemini-3.5-flash-lite`; Codex model/reasoning/token usage: Not available.

## User-provided successful Gemini UI evidence — 2026-12-27

- User supplied a screenshot of the incident view displaying `AI analysis · gemini / gemini-3.5-flash-lite`, a structured analysis, and the `Evidence references validated` indicator.
- This is direct visual evidence that a Gemini analysis response reached the frontend and passed the app's evidence-reference validation.
- Exact HTTP status, provider request ID, and response duration are not visible in the screenshot and remain Not available. The earlier live probe's DNS failure described the Codex execution environment; it does not describe the user's now-successful app session.

## Overall project check — 2026-12-27

- Backend: `..\.venv\Scripts\python.exe -m pytest tests -q` — **52 passed in 0.27s**.
- Frontend: `npm test -- --run` — **6 passed**.
- Build: `npm run build` — **passed** (TypeScript and Vite 8.4.4).
- Local HTTP services: ports 8000 and 5173 had no listener; a start attempt did not make them available. Therefore live `/api/health` and browser HTTP status are unverified in this check. Backend API routes are covered by the automated TestClient suite.
- Separate user-provided screenshot shows a rendered Gemini analysis using `gemini-3.5-flash-lite` with evidence-reference validation. Exact HTTP status and response time remain unavailable.
