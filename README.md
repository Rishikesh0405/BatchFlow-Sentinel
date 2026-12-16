# BatchFlow Sentinel

**Every file has a journey. Every failure has an explanation.**

BatchFlow Sentinel is a synthetic, evidence-first demo for investigating file-driven business batch incidents. The initial slice detects when a configured inbound settlement file has missed its expected arrival deadline, shows the available evidence and downstream wait state, and clearly states that the root cause is unknown.

> **Demo boundary:** all company names, files, timestamps, and events are fictional. This local prototype has no production connectors, database, authentication, AI provider, or recovery executor. It is not a compliance product.

## Current functionality

- Deterministic file-arrival deadline, duplicate, and empty-file checks over one curated synthetic incident.
- Read-only FastAPI endpoints for incident list and detail.
- React incident dashboard with timeline, file expectation, rule results, dependency context, and safe next-check guidance.
- The interface reports that the root cause is unknown; it does not claim an AI investigation has happened.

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

The API is at `http://127.0.0.1:8000`; its OpenAPI page is at `http://127.0.0.1:8000/docs`.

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

## Project documentation

- [Stage 01 — Understand](docs/01-UNDERSTAND/PROJECT_VISION.md)
- [Stage 02 — Plan](docs/02-PLAN/STAGE_02_PLAN.md)
- [Stage 03 — Build log](docs/03-BUILD/BUILD_LOG.md)
- [Security and AI safety plan](docs/02-PLAN/SECURITY_AND_AI_SAFETY_PLAN.md)
- [Verification and release plan](docs/02-PLAN/VERIFICATION_AND_RELEASE_PLAN.md)

## Stack

- React, TypeScript, Vite
- Python, FastAPI, Uvicorn
- PostgreSQL, Supabase Auth, React Flow, Recharts, and AI provider integration are considered for later phases; they are not part of this first slice.

## Security notes

- Use only synthetic data in this repository and demo.
- No credentials are required for the current application.
- Deterministic checks set status; current explanations are fixed rule-based text, not model output.
- Suggestions are read-only. No SQL/shell command or recovery operation can run.
- Revisit authentication, authorization, data retention, and provider terms before accepting non-synthetic data.

## Lifecycle status

Understand and Plan documentation is complete. Build is in progress. Testing, review, shipping, and automation have not been completed. Do not treat planned verification or deployment as achieved results.
