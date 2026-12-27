# BatchFlow Sentinel

**Every file has a journey. Every failure has an explanation.**

BatchFlow Sentinel is a local, synthetic demonstration of evidence-first investigation for file-driven batch incidents. Its first scenario shows a fictional inbound settlement file that missed its expected arrival deadline while a downstream job waits. Deterministic rules establish what the fixture shows; optional AI can summarize the same evidence and must preserve uncertainty.

> **Demo boundary:** all organizations, files, timestamps, and events are fictional. This repository does not provide a production monitoring service, compliance product, or recovery executor.

## Problem

Batch and data operations teams may need to piece together file expectations, scheduler events, and downstream waits across separate systems. This demo explores a focused incident view that puts a configured expectation, observed synthetic evidence, deterministic rule results, and dependency context together. The product hypothesis and intended users are documented in [Stage 01 — Understand](docs/01-UNDERSTAND/PROJECT_VISION.md); it has not been validated with production users.

## Current features

- Deterministic overdue, duplicate, and empty-file rule checks over a curated synthetic scenario.
- Incident list and detail API, evidence timeline, rule results, and configured downstream dependency context.
- Responsive incident desk with API-derived open incident, pipeline risk, failed-job availability, and evidence source indicators; light and dark themes persist locally.
- Sidebar navigation to the pipeline dependency view and supplied evidence events, plus an API refetch action that does not reload the page.
- Optional operator-triggered Gemini structured investigation over only the synthetic incident fixture.
- Server validation that factual AI claims cite supplied evidence IDs and that no unknown evidence IDs appear.
- Simulated approve/reject decision record with a rationale. Recording a decision does not execute or change a job.
- Backend and frontend automated tests for current domain/API behavior and core UI interactions.
- GitHub Actions workflow for backend tests across supported Python versions and frontend tests/build; a GitHub-hosted run is pending because no remote is configured.

Only one missing inbound settlement incident is implemented. There is no production connector, data import, login, PostgreSQL persistence, multi-agent orchestration, RAG, or automation pipeline.

## Screenshots

No screenshots of a running browser session are checked in yet. This keeps the repository clear of mockups presented as working output. See the [local demo guide](docs/06-DOCUMENT/USER_GUIDE.md) for how to run the app before capturing a real screenshot.

## Architecture

The React client calls a local FastAPI API. The Python domain evaluates the fixed fixture independently from the optional model call. Approval decisions are kept in process memory. The current system and planned future boundaries are explained in the [architecture diagrams](docs/diagrams/ARCHITECTURE_DIAGRAMS.md).

```mermaid
flowchart LR
    Operator[Operator] --> Web[React and TypeScript client]
    Web --> API[FastAPI local API]
    Fixture[Synthetic fixture] --> Rules[Deterministic Python rules]
    API --> Rules
    API --> Approval[In-memory approval simulation]
    API -. optional explicit request .-> AI[Gemini structured investigation]
    Rules --> API
    AI -. validated result .-> API
    API --> Web
```

The AI is not authoritative for incident detection. A schema-valid response is not proof of factual correctness; evidence-reference validation only checks that cited IDs exist in the supplied fixture.

## AI investigation flow

The operator can request an investigation from the incident view when the API process has `AI_PROVIDER=gemini`, `GEMINI_API_KEY`, and `GEMINI_MODEL` configured. The API sends a curated synthetic evidence bundle to Google’s Gemini Interactions API, requests structured JSON, and validates the response and evidence IDs. The model receives no shell, database, or recovery tools. AI failures do not replace the deterministic incident status or remove the raw evidence.

The demo uses one provider adapter selected explicitly through `AI_PROVIDER`; only Gemini is currently supported. It never falls back to another provider. Multi-agent orchestration, retrieval, embeddings, and tool calling are deferred because the current fixture does not require them. See [Security and AI safety plan](docs/02-PLAN/SECURITY_AND_AI_SAFETY_PLAN.md).

## Technology

- **Frontend:** React, TypeScript, Vite, Vitest, React Testing Library.
- **Backend:** Python, FastAPI, Pydantic, Uvicorn, pytest.
- **Optional AI:** Google Gen AI Python SDK, called server-side only after an operator request.
- **Not configured:** PostgreSQL, Supabase Auth, hosted infrastructure, recovery integrations, or a GitHub remote. A local GitHub Actions workflow exists; no hosted run has occurred.

Dependencies are pinned in the backend lock files and `web/package-lock.json`. The implementation and trade-offs are recorded in [Technology decisions](docs/02-PLAN/TECHNOLOGY_DECISIONS.md).

## Requirements

- Python 3.11 or newer.
- Node.js 22.12 or newer for the current Vite toolchain.
- npm.

## Install and run locally

From the repository root, start the API in one PowerShell terminal:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements-lock.txt
python -m uvicorn batchflow_sentinel.api:app --app-dir backend --reload
```

The API listens at `http://127.0.0.1:8000`; interactive API docs are at `http://127.0.0.1:8000/docs`.

In a second terminal from the repository root, start the web client:

```powershell
cd web
npm ci
npm run dev
```

Open the local address shown by Vite, usually `http://localhost:5173`. The client defaults to `http://127.0.0.1:8000`. To change that base URL, set `VITE_API_BASE_URL` in an uncommitted `web/.env` file.

If the browser reports a localhost connection error, make sure both the API and Vite terminals are running on the same computer as the browser. See the [local connection troubleshooting steps](docs/06-DOCUMENT/USER_GUIDE.md#if-the-browser-says-localhost-cannot-be-reached).

## Environment configuration

Optional Gemini configuration can be set in the API server process environment or in an ignored `backend/.env` file for local development. Copy `backend/.env.example` to `backend/.env`, then add your Gemini key to `GEMINI_API_KEY`:

```powershell
$env:AI_PROVIDER = "gemini"
$env:GEMINI_API_KEY = "your-server-side-key"
$env:GEMINI_MODEL = "gemini-3.5-flash-lite"
$env:GEMINI_TIMEOUT_SECONDS = "60"
$env:GEMINI_MAX_RETRIES = "2"
python -m uvicorn batchflow_sentinel.api:app --app-dir backend --reload
```

`GEMINI_TIMEOUT_SECONDS` is optional and accepts whole seconds from 10 to 120; the default is 60. `GEMINI_MAX_RETRIES` accepts 0, 1, or 2 retries after the initial request; the default is 2, with 1-second then 2-second exponential backoff. Only timeouts, connection failures, and temporary 408/5xx responses are retried. A 429 is retried only when it clearly reports temporary rate limiting, never when it indicates quota exhaustion. Authentication and model errors are not retried. If Gemini remains unavailable, the deterministic incident summary and evidence remain available.

Never commit a real key or put it in a `VITE_` variable or browser bundle. `backend/.env.example` is safe to commit; `backend/.env` is ignored by Git. Process environment variables take precedence over `.env`. The API reports the selected provider and configuration presence separately from connection status. It does not call Gemini until the operator selects **Generate Gemini analysis**. Gemini interactions are requested with storage disabled. After a failed request, the backend logs a redacted diagnostic line with provider error type, status/code, request ID, model, and key-presence boolean; the public response gives safe, categorized guidance for timeouts, network failures, credential errors, quota limits, and provider outages.

## API

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/api/health` | Service status, demo mode, and AI configuration presence. |
| `GET` | `/api/incidents` | Synthetic incident summary list. |
| `GET` | `/api/incidents/{incident_id}` | Incident detail, evidence, rules, dependencies, guidance, and simulated approvals. |
| `POST` | `/api/incidents/{incident_id}/investigate` | Explicitly requested optional AI analysis. |
| `POST` | `/api/incidents/{incident_id}/approval` | Records a simulated approve/reject decision; no job is executed. |

Full request and response schemas are available from the local OpenAPI page at `http://127.0.0.1:8000/docs` after starting the API.

## Database setup

There is no database to configure for this demo. Incident data comes from a Python fixture and simulated approval history is held in memory, which resets when the API process restarts. The ER diagram in the [architecture diagram set](docs/diagrams/ARCHITECTURE_DIAGRAMS.md#8-logical-database-er-diagram--proposed-only) is a future logical proposal, not a deployed schema.

## Tests and build

Backend tests from the repository root:

```powershell
python -m pip install -r backend\requirements-dev-lock.txt
python -m pytest
```

Frontend behavior tests and production build:

```powershell
cd web
npm ci
npm test
npm run build
```

The existing suite uses synthetic data; provider calls are mocked. See the [Stage 04 Test Report](docs/04-TEST/TEST_REPORT.md) for recorded results. Browser end-to-end and manual accessibility checks remain open.

## Deployment

The supported run path is local development only. No hosted environment, container, release workflow, or deployment credentials are configured. Do not expose this unauthenticated API to a public or shared network. A future hosted design needs an approved privacy boundary, authentication and authorization, persistence, provider review, security checks, and a separate owner decision to publish or deploy. No cloud deployment steps are claimed here.

## Security and privacy

- Use only the fictional fixture and synthetic values.
- Keep provider credentials on the API server. Do not commit secrets.
- Treat evidence and log-like text as untrusted input.
- Deterministic rules establish incident facts. AI output may summarize evidence but is not proof of cause.
- The API checks response shape and evidence references, not semantic truth.
- Approval history is in memory and unauthenticated; it is not a durable audit record.
- No SQL or shell command runs, and no recovery action can execute.
- The client imports fonts from Google Fonts, which creates an external browser request; see the low-severity finding in the [Stage 05 Review Report](docs/05-REVIEW/REVIEW_REPORT.md).
- Revisit authentication, authorization, retention, and provider terms before any non-synthetic use.

## Codex lifecycle documentation

| Stage | Artifact or status |
|---|---|
| 01 Understand | [Project vision and discovery documents](docs/01-UNDERSTAND/PROJECT_VISION.md) |
| 02 Plan | [Stage 02 plan](docs/02-PLAN/STAGE_02_PLAN.md) and supporting plans |
| 03 Build | [Build log](docs/03-BUILD/BUILD_LOG.md) |
| 04 Test | [Test report](docs/04-TEST/TEST_REPORT.md) |
| 05 Review | [Review report](docs/05-REVIEW/REVIEW_REPORT.md) |
| 06 Document | [Documentation report](docs/06-DOCUMENT/DOCUMENTATION_REPORT.md), [user guide](docs/06-DOCUMENT/USER_GUIDE.md), and [diagrams](docs/diagrams/ARCHITECTURE_DIAGRAMS.md) |
| 07 Ship | [Release readiness](docs/07-SHIP/RELEASE_READINESS.md); local preparation complete, publication/deployment not performed. |
| 08 Automate | [Status](docs/08-AUTOMATE/README.md) and [automation report](docs/08-AUTOMATE/AUTOMATION_REPORT.md); workflow added, GitHub-hosted run pending a remote. |

The [Codex Evidence Pack summary](CODEX_EVIDENCE/EVIDENCE_SUMMARY.md) links to eight stage records and lists evidence that has not been captured. The older [docs-level evidence index](docs/CODEX_EVIDENCE/README.md) remains available for links to lifecycle reports.

## Roadmap

1. Complete a real browser and accessibility review of the current synthetic flow.
2. Decide whether to remove the Google Fonts request or bundle approved font assets.
3. Evaluate a hosted demo only after documenting identity, authorization, data retention, and provider boundaries.
4. Add persistence, integrations, expanded scenarios, AI evaluation, or recovery execution only after a separately reviewed plan and owner approval.

Do not treat roadmap items as implemented commitments.
