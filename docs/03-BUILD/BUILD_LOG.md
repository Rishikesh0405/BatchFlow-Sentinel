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
