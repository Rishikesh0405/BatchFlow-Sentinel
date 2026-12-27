# Stage 03 — Build Evidence

## Actual prompt and response

- **Recorded user prompt:** “yes i checked phase 2 but if form your end if is there any change then do it and i give you my approval for the phase 3”. Source: [`BUILD_LOG.md`](../../docs/03-BUILD/BUILD_LOG.md).
- **Relevant output:** Synthetic incident domain/rules, fixture, FastAPI endpoints, React/TypeScript client, optional user-triggered AI investigation, in-memory approval simulation, dependency manifests, and README updates. The source report distinguishes implemented behavior from deferred features.
- **Human decision:** User approved Phase/Stage 03 and allowed planning changes; report records the local-only synthetic first-slice defaults.

## Metadata and capabilities

- **Date:** 2026-12-16, as recorded in the build log. Git commit `bb02f9f` is dated 2026-12-16T21:54:15+05:30; later build commits are listed in the source report and Git history.
- **Model:** Existing report records GPT-6 as the Codex session label. Reasoning effort is Not available. No external model API call was made.
- **Token usage:** Not available.
- **Capabilities/tools:** Workspace inspection/editing, web research for framework and API documentation, local Python/Node/Git inventory, dependency installation, npm build, and Python compileall, as recorded in the source report.

## Files and results

- **Files:** See [`BUILD_LOG.md`](../../docs/03-BUILD/BUILD_LOG.md), backend source, `web/`, dependency lock files, `.env.example` entries, and README. A complete historical per-file transcript is Not available.
- **Recorded verification:** `npm run build` passed; Python `compileall` passed. Automated tests and live runtime checks were not run during this build step, per the report.
- **Screenshots:** No screenshot is recorded in the build report or checked in as a repository artifact.
- **Known boundary:** No database, authentication, live connector, durable approval history, or recovery executor was implemented in this stage.

## UI follow-up recorded 2026-12-25

- **Prompt:** “which part is remaining and start making as soon as possible after that we have to deploy also”.
- **Output:** The Stage 03 follow-up in [`BUILD_LOG.md`](../../docs/03-BUILD/BUILD_LOG.md) records the UI changes. Implemented files: `web/src/App.tsx`, `web/src/feature-styles.css`, `web/src/App.test.tsx`, and `README.md`.
- **Model/reasoning/tokens:** Current Codex label GPT-6; reasoning effort and token usage Not available.
- **Tools:** Workspace inspection/editing, frontend test/build commands, local browser attempt. Browser visual verification failed due local server isolation; details in Stage 04/05 records.
- **Human direction:** User asked to start the remaining work and said deployment would follow. No deployment destination was specified.

## Dashboard correction — 2026-12-25

- **Prompt:** “make it professional and check the error and the dashboard should be worked as per our plan”.
- **Output:** Restored the planned four dashboard indicators. Failed jobs now say “Not reported” because the API has no failed-job feed; blocked stages remain in the pipeline dependency panel. The page heading date is dynamic.
- **Files:** `web/src/App.tsx`, `web/src/App.test.tsx`, `web/src/feature-styles.css`, plus updated stage records.
- **Verification:** Frontend test suite passed 5 tests; production build passed. Local HTTP/browser timeout is recorded separately and not described as an application error.


## Screenshot-guided visual follow-up — 2026-12-25

- **Prompt:** “yes i check  it but UI is still not that much clean and attractive make it and add it”.
- **Evidence:** Three user-provided screenshots show the app loaded and API connected, with small type, tight table wrapping, and whitespace while scrolling.
- **Changes:** Increased typography/spacing, widened the split view, stacked list/detail below 1450 px, made the incident list sticky on wide screens, removed inert controls, and reads priority from API data.
- **Verification:** Frontend tests 5 passed; production build passed. No post-change screenshot was captured.

## OpenAI troubleshooting follow-up — 2026-12-25

- **User prompts/evidence:** User asked to solve the displayed AI investigation error and then provided two Uvicorn access-log lines showing `POST /api/incidents/inc-20261216-001/investigate` returned 502. These logs confirm the request reached the API but contain no provider failure detail.
- **Change:** Added a safe backend warning containing exception type, optional provider HTTP status, and request ID only. Exception text, API key, and request payload are not logged; the public response remains generic.
- **Files:** `backend/batchflow_sentinel/api.py` and [`BUILD_LOG.md`](../../docs/03-BUILD/BUILD_LOG.md).
- **Model/reasoning/tokens:** Codex model label and reasoning effort for this precise edit are Not available in the repository; token use Not available. No external OpenAI call was made by Codex.
- **Verification:** Not run. Restart the backend and click the AI analysis button once to capture the new diagnostic warning. The actual provider failure is still unknown.

## Full OpenAI integration investigation — 2026-12-25

- **Prompt:** “Perform a complete investigation of the OpenAI integration” and inspect configuration/request flow, safely log provider failure details, make the smallest fix, reflect truthful frontend status, validate, and update stages 03/04. The user explicitly prohibited exposing the API key.
- **Finding:** The user's prior 502 passed the route's nonempty key/model check; failure is downstream of configuration presence. The exact provider error was not in Uvicorn access logs. In this execution environment, no key/model variables were present, no `backend/.env` existed, and the user's desktop localhost server was unreachable. These observations do not establish variables in the user's separate terminal.
- **Implementation:** Added redacted diagnostic fields; status distinguishes unavailable, configured/not checked, connected after successful real investigation, and failed after request failure. `gpt-4o-mini` and Responses structured output were verified against official docs; shutdown is scheduled for 2027-01-14.
- **Files/results:** See [`BUILD_LOG.md`](../../docs/03-BUILD/BUILD_LOG.md) and [`TEST_REPORT.md`](../../docs/04-TEST/TEST_REPORT.md). Backend pytest: 26 passed. Frontend Vitest: 6 passed. Production build: passed.
- **Live-provider result:** Not available. No live OpenAI request was made by Codex because this process had no credentials and could not reach the user's backend. The user must restart the backend and trigger one request to capture the safe diagnostic and verify a real response.

### `.env` support and actual provider diagnosis — 2026-12-25

- **User update:** User created `backend/.env` containing their API key and model. Codex checked only file presence and later booleans; the file content and key were never printed.
- **Change:** Added local loading for `OPENAI_API_KEY` and `OPENAI_MODEL` from root/backend `.env`, with existing process environment taking precedence. The parser is restricted to those two names and adds no dependency. Git ignore already covers both files.
- **Actual connection result:** Safe configuration check showed key present and model `gpt-4.1-mini`. A real OpenAI request returned `429 RateLimitError`, `credit_balance_exhausted`, “You have no credits remaining.” The live endpoint returned generic 502 and emitted the redacted diagnostic with that cause. This identifies account credit exhaustion as the root cause.
- **Validation:** Latest backend tests **27 passed**; frontend tests **6 passed**; build **passed**. A successful provider response and live report rendering remain blocked until the OpenAI account has credits.

## Gemini-only provider setup — 2026-12-26

- **Actual user direction:** Switch local `.env` setup to Gemini, remove current OpenAI app setup, and leave the key for the user to add.
- **Implementation:** Replaced the active adapter/dependency/configuration with Google Gen AI SDK 3.12.0 and Gemini Interactions structured output; preserved evidence-grounding checks and deterministic UI behavior. Added Gemini environment variables, no automatic provider fallback, timeout/retry settings, and safe provider diagnostics. Updated client labels, docs, and dependency locks.
- **Local secret handling:** Replaced ignored `backend/.env` without displaying or reading its former contents; `GEMINI_API_KEY` is blank. No key was requested or handled.
- **Provider result:** No live Gemini call. Mock SDK tests do not establish connectivity.
- **Files and results:** See `docs/03-BUILD/BUILD_LOG.md` and `docs/04-TEST/TEST_REPORT.md`.
- **Model/reasoning/tokens:** Not available for this task.

## Gemini live error follow-up — 2026-12-26

- Safe configuration check: Gemini selected, key present, configured model `gemini-3.8-flash`; no key text was printed.
- Authenticated model listing succeeded and included the configured model. The Interactions investigation timed out at 20 seconds and again at 60 seconds. A separate minimal generation request returned provider HTTP/code 503 with a high-demand message. Google API host DNS and HTTPS were reachable.
- Increased timeout to 60 seconds and added safe categorized public error messages; details are in `docs/03-BUILD/BUILD_LOG.md`.
- No live investigation succeeded. Backend 34 tests, frontend 6 tests, and production build passed; tests use provider test doubles.
- Model/reasoning/tokens: Not available.

## Bounded timeout and actual Gemini endpoint test — 2026-12-26

- User approved timeout/error refinements and asked to keep unrelated frontend untouched.
- Set `GEMINI_TIMEOUT_SECONDS` default 60, bounded 10–120 seconds; one attempt only. Added tests for invalid values, timeout messages, and 503/504 handling.
- SDK `google-genai==3.12.0`; authenticated listing returned 34 models and included `gemini-3.8-flash`. Prompt 435 characters; fixture payload 2,136 bytes.
- Real minimal generation returned 504 Deadline expired. Real incident POST returned 502 from upstream 503 `service_unavailable` (model high demand). No model response was produced. This is recorded as provider capacity/latency, not a code-created success.
- Backend tests: 42 passed in 0.36s. No frontend component changed. See `docs/03-BUILD/BUILD_LOG.md`.

- Latest live incident retry after changes: HTTP 502 / `APITimeoutError` at 60 seconds, with no provider response status or request ID. New API detail correctly says the provider may be under load. No successful report.

## Bounded Gemini retries and current connectivity diagnostic — 2026-12-27

- **User prompt and approval:** User reported Google AI Studio usage of 19,925 input tokens, 8,220 output tokens, 38 requests, and 499/503/504 errors; requested model comparison, live minimal and incident calls, bounded timeout, no more than two exponential-backoff retries, no auth/model/quota retries, preserved deterministic behavior, and Build/Test evidence. User approved the plan before implementation.
- **Configuration finding:** Safe inspection found `backend/.env` has `GEMINI_MODEL=gemini-3.5-flash-lite`; the current shell process has no model override. The user's 3.8 report may reflect a previously started server. Key value was not read into output or modified.
- **Changes:** Added `GEMINI_MAX_RETRIES` (default 2, valid 0–2) and 1s/2s exponential backoff for timeout, connection errors, HTTP 408, and temporary HTTP 5xx. A 429 is retried only when clearly temporary throttling without quota/billing wording. Authentication, other 4xx (including invalid model), and quota errors are not retried. SDK retry attempts remain 1 so the application retry bound is explicit. Deterministic evidence and fallback remain intact.
- **Files:** `backend/batchflow_sentinel/investigation.py`, `backend/batchflow_sentinel/api.py`, `backend/tests/test_investigation.py`, `backend/tests/test_api.py`, `backend/.env.example`, `README.md`, and Build/Test documentation. Existing ignored `backend/.env` was left untouched.
- **Actual live diagnostic:** Current config resolved to Gemini, key present, `gemini-3.5-flash-lite`, timeout 60s, retries 2. DNS failed before Google returned any HTTP response: `APIConnectionError`, `[Errno 11001] getaddrinfo failed`. Direct minimal request failed after 1,000ms. The full structured incident request exhausted retries after 3,057ms including backoff. No HTTP status, request ID, or provider output was available; no AI report is claimed. Earlier authenticated model listing in this conversation included Flash-Lite, but current listing could not be refreshed.
- **Prompt/settings:** `google-genai 3.12.0`; system instruction 435 characters; compact evidence JSON 2,136 bytes, two evidence IDs; structured JSON schema and citation validation remain. No generation/thinking parameter was added.
- **Model/reasoning/tokens:** Resolved local model: `gemini-3.5-flash-lite`. Codex model, reasoning effort, and token usage: Not available.

## User-confirmed Gemini response — 2026-12-27

- User supplied a screenshot of the incident desk showing `AI analysis · gemini / gemini-3.5-flash-lite`, a rendered structured investigation, and `Evidence references validated`.
- This screenshot confirms the frontend received and displayed an AI investigation for the configured Flash-Lite model after the earlier Codex environment DNS failures.
- The screenshot does not expose an exact HTTP status, request ID, or elapsed request time. Those values remain Not available; no timing/status is inferred from the visual result.
- The result distinguishes cited facts from an unknown source-side cause and retains the deterministic summary. No secret is visible in the supplied screenshot.

## Overall local regression check — 2026-12-27

- Backend suite: **52 passed in 0.27s**.
- Frontend suite: **6 passed**.
- Frontend production build: **passed** (TypeScript and Vite 8.4.4).
- HTTP runtime check: no process was listening on ports 8000 or 5173. A local start attempt did not bring either listener up, so live health/page HTTP checks remain unverified from this execution environment. Existing API behavior is covered by the backend TestClient suite, and the user-provided screenshot separately confirms the Gemini analysis appeared in the UI.
- This check does not claim production readiness or live Gemini connectivity beyond the user-provided successful UI evidence.
