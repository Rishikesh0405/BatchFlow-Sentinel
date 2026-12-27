# BatchFlow Sentinel â€” Deployment Plan

**Status:** prepared for owner decision; no deployment configuration or remote service was created.
**Date:** 2026-12-25.

## Recommended first target

For a reviewable staging deployment, use a static frontend host for `web/` and an ASGI web service for `backend/`. Vercel documents Vite static builds and serving the `dist/` directory; Render documents FastAPI web-service deployment with Uvicorn. This pairing is a proposal, not an owner-selected destination.

- **Frontend:** Vercel, project root `web`, build command `npm run build`, output `dist`, environment variable `VITE_API_BASE_URL=<API service URL>`.
- **API:** Render Web Service, root `backend`, build command `pip install -r requirements-lock.txt`, start command `uvicorn batchflow_sentinel.api:app --host 0.0.0.0 --port $PORT`.
- **CORS:** Current API only allows local development origins. Once the frontend URL is selected, add that exact origin to the API allow-list; do not use a wildcard.
- **Source:** Connect a Git provider repository and deploy from a reviewed branch. Current local repository has no configured remote.

References: [Vercel Vite deployment](https://vercel.com/docs/frameworks/frontend/vite), [Vercel Git deployment](https://vercel.com/docs/git), and [Render FastAPI deployment](https://render.com/docs/deploy-fastapi).

## Release gate

The current API has no authentication. Its data is synthetic and approval state is in memory, but endpoints are still callable by any client that can reach the API. The existing project boundary says not to expose this API on a public or shared network. Before any public deployment, the owner must approve a security plan that adds an access-control boundary and reviews CORS, secret handling, provider configuration, and the approval endpoint. CORS alone does not authenticate users.

The first deployment should be a private preview behind a host-provided access gate if the selected host/account supports it, with no Gemini key configured until server-side secret storage is ready. Otherwise, keep the app local until an application authentication plan is approved. No real data or credentials should be placed in the fixture or browser environment.

## Checks after target selection

1. Confirm provider, private/public visibility, repository destination, branch, and account access.
2. Configure the frontend API base URL and the API's exact allowed frontend origin.
3. Keep provider keys server-side; leave AI disabled unless the owner configures it.
4. Run backend tests, frontend tests, and production build on the final deployment commit.
5. Deploy a preview, then verify health, incident list/detail, theme, AI-disabled behavior, and simulated approval behavior from the hosted UI.
6. Record the actual URLs, commit, deploy output, verification, and any remaining constraints in Stage 07 evidence.

## Decisions still needed

- Host choice and whether the target is private preview or public demo.
- Git provider/repository URL. No remote is currently configured.
- If public: approved access-control design before deployment; this codebase is not currently ready for unauthenticated public exposure.
- License choice before publishing the source publicly; no `LICENSE` file exists.
