# BatchFlow Sentinel

**Every file has a journey. Every failure has an explanation.**

BatchFlow Sentinel is a synthetic, evidence-first demo for investigating file-driven business batch incidents. The initial slice detects when a configured inbound settlement file has missed its expected arrival deadline, shows the available evidence and downstream wait state, and clearly states that the root cause is unknown.

> **Demo boundary:** all company names, files, timestamps, and events are fictional. This local prototype has no production connectors, database, authentication, or recovery executor. It is not a compliance product.

## Current functionality

- Deterministic file-arrival deadline, duplicate, and empty-file checks over one curated synthetic incident.
- FastAPI endpoints for incident list/detail, optional AI investigation, and an in-memory approval simulation.
- React incident dashboard with timeline, file expectation, rule results, dependency context, and safe next-check guidance.
- Optional, explicitly requested OpenAI analysis over the synthetic fixture, with structured claims and server-side evidence-reference validation.
- Simulated approve/reject decision record for a retry proposal; no job is executed or changed.
- The interface reports when AI is not configured and keeps deterministic evidence visible either way.

## Requirements

- Python 3.11 or newer.
- Node.js 22.12 or newer for the current Vite toolchain.
- npm.

## Run locally

From the repository root, open two terminals.

### API

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements-lock.txt
python -m uvicorn batchflow_sentinel.api:app --app-dir backend --reload
```

The API is at `http://127.0.0.1:8000`; its OpenAPI page is at `http://127.0.0.1:8000/docs`. To enable optional AI analysis, set `OPENAI_API_KEY` and `OPENAI_MODEL` in this API process environment before starting it. `backend/.env.example` documents the variable names only. No external model call occurs until an operator selects **Generate AI analysis** in the incident view.

### Web app

```powershell
cd web
npm ci
npm run dev
```

Open the local URL printed by Vite. The client expects the API at `http://127.0.0.1:8000` by default. To change it, set `VITE_API_BASE_URL` in a local `.env` file under `web/` (never place secrets there).

## API endpoints

- `GET /api/health` — service status.
- `GET /api/incidents` — synthetic incident summary list.
- `GET /api/incidents/{incident_id}` — incident detail, source evidence, rules, dependencies, and read-only guidance.
- `POST /api/incidents/{incident_id}/investigate` — explicitly requested AI analysis. Sends only the synthetic incident bundle when `OPENAI_API_KEY` and `OPENAI_MODEL` are configured.
- `POST /api/incidents/{incident_id}/approval` — records a simulated approve/reject decision in memory; does not execute a job.

## Testing

### Backend unit and API tests

```powershell
python -m pip install -r backend\requirements-dev-lock.txt
python -m pytest
```

### Frontend behavior tests and production build

```powershell
cd web
npm ci
npm test
npm run build
```

The current suite covers deterministic rules, API behavior, evidence-reference validation, and key incident-desk interactions. AI provider calls are mocked in tests. Browser-level end-to-end tests and a manual accessibility review have not been completed.

## Project documentation

- [Stage 01 — Understand](docs/01-UNDERSTAND/PROJECT_VISION.md)
- [Stage 02 — Plan](docs/02-PLAN/STAGE_02_PLAN.md)
- [Stage 03 — Build log](docs/03-BUILD/BUILD_LOG.md)
- [Stage 04 — Test report](docs/04-TEST/TEST_REPORT.md)
- [Stage 05 — Review report](docs/05-REVIEW/REVIEW_REPORT.md)
- [Security and AI safety plan](docs/02-PLAN/SECURITY_AND_AI_SAFETY_PLAN.md)
- [Verification and release plan](docs/02-PLAN/VERIFICATION_AND_RELEASE_PLAN.md)

## Stack

- React, TypeScript, Vite
- Python, FastAPI, Uvicorn
- PostgreSQL, Supabase Auth, React Flow, Recharts, and Gemini are considered for later phases; they are not part of this first slice.

## Security notes

- Use only synthetic data in this repository and demo.
- No credentials are required for the local deterministic application. OpenAI variables are optional and server-side only.
- Deterministic checks set status. AI runs only after an operator selects the analysis button and receives only synthetic fixture data.
- The backend validates output shape and evidence IDs; this does not guarantee the model's interpretation is correct.
- Approval history is in memory and resets when the API restarts. It is a demo simulation, not identity or durable audit evidence.
- No SQL/shell command or recovery operation can run.
- Revisit authentication, authorization, data retention, and provider terms before accepting non-synthetic data.

## Lifecycle status

Understand, Plan, the first Build slice, and Stage 05 review are documented. Stage 04 automated backend and frontend tests pass, and the frontend production build succeeds. The Stage 05 review fixed whitespace-only approval rationale validation; its backend regression suite passes. Shipping and automation have not been completed. Browser-level end-to-end tests and manual accessibility review remain open.
