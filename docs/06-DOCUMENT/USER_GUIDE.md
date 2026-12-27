# Local Demo User Guide

BatchFlow Sentinel runs as a local synthetic incident desk. Follow these steps to inspect the fictional missing settlement file scenario.

## Start the API

From the repository root in PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements-lock.txt
python -m uvicorn batchflow_sentinel.api:app --app-dir backend --reload
```

The API listens at `http://127.0.0.1:8000`. Its interactive OpenAPI page is at `http://127.0.0.1:8000/docs`.

## Start the web client

Open a second PowerShell terminal at the repository root:

```powershell
cd web
npm ci
npm run dev
```

Open the local address printed by Vite, usually `http://localhost:5173`. The client calls the API at `http://127.0.0.1:8000` by default. To use another API base URL, set `VITE_API_BASE_URL` in an uncommitted `web/.env` file.

### If the browser says localhost cannot be reached

Both servers must be running on the same computer/network environment as the browser. Keep each terminal open while using the app. In the API terminal, from the repository root:

```powershell
.\.venv\Scripts\Activate.ps1
python -m uvicorn batchflow_sentinel.api:app --app-dir backend --host 127.0.0.1 --port 8000
```

In a second terminal, from the repository root:

```powershell
cd web
npm run dev -- --host 127.0.0.1 --port 5173
```

Then check `http://127.0.0.1:8000/api/health` and reload `http://localhost:5173/`. A server started in a separate Codex execution environment may not be reachable from the desktop browser; start these commands on the computer that is opening the page.

## Investigate the seeded incident

1. Open the single incident in the incident desk.
2. Read the deterministic overdue-file rule and timeline. Evidence IDs identify the synthetic scheduler expectation and the downstream job waiting for the file.
3. Review the configured dependency states. They are fixture context and do not come from a live scheduler.
4. The root cause is unknown because no transfer-system arrival or partner acknowledgement evidence is supplied.
5. Optional Gemini analysis is unavailable unless `AI_PROVIDER=gemini`, `GEMINI_API_KEY`, and `GEMINI_MODEL` are set in the API process environment or ignored `backend/.env`. Only select the analysis action when you want the synthetic fixture sent for analysis. The API key must remain on the server.
6. The approve/reject panel records a simulated decision with a rationale. It does not execute or change a job. Its history is held in process memory and resets when the API restarts.

## API routes

| Method and path | Purpose |
|---|---|
| `GET /api/health` | Reports local demo mode and whether AI configuration is present. |
| `GET /api/incidents` | Returns the seeded incident summary. |
| `GET /api/incidents/{incident_id}` | Returns incident, evidence, deterministic rules, dependency context, guidance, and simulated approvals. |
| `POST /api/incidents/{incident_id}/investigate` | Runs the explicitly requested optional AI investigation. |
| `POST /api/incidents/{incident_id}/approval` | Records a simulated approve/reject choice; runs no action. |

The API has no authentication and is for local synthetic use. Do not expose it to a network or send real data to it.

## Database and deployment status

There is no database setup: PostgreSQL is not configured, and the fixture and approvals are in process memory. Run the API and web client locally as described above. No hosted deployment instructions are available because no deployment target or infrastructure is configured. See the architecture diagrams for proposed future components, clearly marked as not implemented.

## Testing

From the repository root, install backend test dependencies and run pytest:

```powershell
python -m pip install -r backend\requirements-dev-lock.txt
python -m pytest
```

For frontend tests and the production bundle:

```powershell
cd web
npm ci
npm test
npm run build
```

See [Stage 04 test report](../04-TEST/TEST_REPORT.md) for the recorded results. Browser-level E2E and manual accessibility checks remain open.

## Screenshots

No application screenshots are included in this repository yet. Add captures only from a real local application session with synthetic data; do not present a mockup as a working application screenshot.

Optional `GEMINI_TIMEOUT_SECONDS` controls the Gemini request budget. It defaults to 60 seconds and accepts whole values from 10 to 120. A timeout or provider 503/504 leaves the deterministic incident summary available and does not create an AI report.
