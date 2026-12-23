# Stage 08 — Automate

**Status:** local CI workflow added; GitHub-hosted execution has not been observed because the repository has no remote.

## Workflow

[`ci.yml`](../../.github/workflows/ci.yml) runs on pushes, pull requests, or manual dispatch. It has read-only `contents` permission and no secrets, release, or deployment steps. The workflow references versioned releases of [checkout](https://github.com/actions/checkout/releases), [setup-python](https://github.com/actions/setup-python/releases), and [setup-node](https://github.com/actions/setup-node/releases).

- Backend: installs `backend/requirements-dev-lock.txt` and runs pytest on Python 3.11 and 3.14.
- Frontend: runs `npm ci`, `npm test`, and `npm run build` on Node.js 22.12.0.
- Jobs run independently on GitHub-hosted Ubuntu runners.

## Verification boundary

The workflow syntax and commands were reviewed locally. The backend tests, frontend tests, and frontend build pass in the local workspace. No GitHub Actions run can be claimed until an owner configures a remote and pushes the workflow. Publishing and deployment are not part of this workflow and still need separate approval. See the [automation report](AUTOMATION_REPORT.md) for the actions and verification limits.
