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
