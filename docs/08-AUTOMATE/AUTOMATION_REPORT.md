# Stage 08 — Automation Report

**Date:** 2026-12-22  
**Status:** CI workflow added locally; GitHub-hosted execution is pending repository remote setup.

## Automation added

Added [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml), triggered by pushes, pull requests, and manual dispatch. It runs with `contents: read` permission, uses no secrets, and has no release or deployment steps.

| Job | Environment | Steps |
|---|---|---|
| Backend tests | Ubuntu, Python 3.11 and 3.14 matrix | Install `backend/requirements-dev-lock.txt`; run `python -m pytest`. |
| Frontend checks | Ubuntu, Node.js 22.12.0 | `npm ci`; `npm test`; `npm run build`. |

The action references are pinned to full commit SHAs and retain the release labels in comments: `actions/checkout` v6.1.0, `actions/setup-python` v7.1.0, and `actions/setup-node` v7.2.0. The SHA references were checked against the [official checkout commit](https://github.com/actions/checkout/commit/d23441a48e516b6c34aea4fa41551a30e30af803), [setup-python commit](https://github.com/actions/setup-python/commit/6d4fd22b20465ccc0f7354476588e8df7c9ca0e0), and [setup-node commit](https://github.com/actions/setup-node/commit/8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce). Updates should change the SHA and release comment together after review.

## Verification

- Before adding the workflow, local backend verification from `backend/`: `..\\.venv\\Scripts\\python.exe -m pytest` — **26 passed** in 0.41 seconds.
- Local frontend verification from `web/`: `npm test` — **1 file, 3 tests passed**.
- Local production bundle from `web/`: `npm run build` — passed, including TypeScript build and Vite bundle.
- These local commands match the CI job commands. They verify application behavior on this workspace, not GitHub runner execution or the Python 3.11 matrix leg.
- No GitHub-hosted Actions run was possible because `git remote -v` returned no configured remote. The workflow has not been pushed.
- No CI syntax linter or GitHub parser was available in the workspace at the time of this report. The YAML was inspected for structure and command paths; a GitHub Actions run remains the definitive workflow validation.

## Scope boundary

The workflow only checks code. It does not publish packages, create releases, push branches, or deploy. No credential is needed for the current jobs. Public repository creation and deployment remain outside this approved local Stage 08 change.

## Actual prompt and capabilities

- **User instruction:** “okay i give you the approval stage 8”.
- **Capabilities used:** local source and Git inspection, GitHub release research for workflow actions, backend/frontend tests and production build, and workflow/documentation edits.
- **Model:** GPT-6 for this Codex session. Exact reasoning-effort configuration was unavailable. No external model was called.
