# Test coverage audit

## Tests run during this audit

- Backend, from `backend`: `..\.venv\Scripts\python.exe -m pytest tests -q` — **52 passed in 0.30s**.
- Frontend, from `web`: `npm test -- --run` — **6 passed** in one test file.
- Frontend build, from `web`: `npm run build` — **passed**; TypeScript and Vite 8.4.4 produced the bundle.
- No live localhost check completed: ports 8000 and 5173 had no listeners and a start attempt did not expose them.
- No live provider request was made as part of the audit. The earlier user-provided screenshot shows one Gemini result; exact response status and latency are not available.

## Existing coverage

| Area | Current evidence | Gap |
|---|---|---|
| Missing/late file rule | Unit tests cover overdue, before deadline, exact deadline, and late arrival. | No continuously arriving feed or dynamic expectation configuration. |
| Duplicate file rule | Unit test for two matching arrivals. | No real duplicate event source or duplicate delivery lifecycle. |
| Empty file | Zero-byte and missing/invalid size cases tested. | No content/schema/header/encoding/file metadata validation. |
| Time handling | Naive timestamp rejection and timezone-equivalent case. | Conflicting event source/received timestamps and clock-skew policy absent. |
| API incidents | List/detail and unknown ID paths tested; one fixture. | No create/update/resolve/pagination/filter/history API exists. |
| AI output | Structured parsing, unknown evidence ID, uncited fact, valid result, provider errors, retries, timeout/config tested. | Provider test doubles only; semantic support, relevant citations, summary grounding, injection resilience, and live performance untested. |
| Approval | Validation, rationale, recorded simulation and no execution tested. | No auth, durable audit, multi-user or restart behavior; no actual executor by design. |
| Frontend | Six tests cover deterministic UI, user-triggered AI, error status, approval simulation, KPIs/theme, refresh. | No browser E2E, keyboard/accessibility, responsive visual, offline/slow-network, or real API contract test. |
| CI | Local workflow is versioned and structurally inspected. | No remote and no hosted Actions run. |

## Missing tests by requested product capability

- Real file watch/arrival/validation: not implemented, so connector tests cannot currently exist.
- Failed-job feed and database mismatch: not implemented.
- SLA variants: only one deadline expectation exists.
- Incident lifecycle/recurrence/MTTD/MTTR: no persistent event history.
- Security: no authentication/authorization tests or dependency/secret scan evidence.
- E2E: no test starts API + Vite and exercises the real HTTP flow.

## Recommended end-to-end demo scenario

1. Start the API and Vite from README commands; verify `GET /api/health`, incident list and detail.
2. Show synthetic overdue expectation, deterministic rule results, dependency stages, and the unknown source-side cause.
3. Trigger one Gemini investigation and capture model, actual HTTP status, duration, structured output, and cited IDs from the safe API/UI result.
4. Stop/disable provider availability and show deterministic view retained with actionable safe error, no false connected state.
5. Record an approve/reject simulation and show the explicit “No job was run” note.
6. Restart the API and demonstrate the current limitation that approval history is in memory and resets; do not frame it as durable audit history.

Live model calls should be optional in CI and should never be represented by test doubles as connectivity evidence.
