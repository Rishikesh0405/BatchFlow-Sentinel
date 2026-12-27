# BatchFlow Sentinel — contributor instructions

## Product and safety boundary

- Use fictional organizations and synthetic data only. Never add employer code, production logs, customer records, credentials, or internal architecture.
- Deterministic rules establish incident facts. AI may summarize supplied evidence but must distinguish facts, hypotheses, recommendations, and unknowns.
- A factual AI claim must reference evidence IDs from the supplied incident. JSON/schema validity alone does not prove a claim is true.
- Keep SQL and shell suggestions inert. Do not add a recovery executor or production integration without a separate reviewed plan and explicit project-owner authorization.
- Do not commit secrets. Keep provider keys on the server and use placeholders in `.env.example`.

## Current implementation boundary

- `backend/batchflow_sentinel/` contains the deterministic domain, incident API, optional user-triggered Gemini investigation, and in-memory approval simulation. It has no recovery executor.
- `web/` contains the React client.
- The first scenario is the fictional missing inbound settlement file. Do not expand incident types until the current flow is reviewed.
- The current demo is local and fixture-based. PostgreSQL and authentication are not configured. Gemini calls require server-side environment variables and a user click; they receive only the synthetic fixture.

## Working conventions

- Keep domain rules independent from FastAPI and UI concerns.
- Preserve timezone-aware timestamps in UTC and stable evidence identifiers.
- Treat event attributes and log-like text as untrusted input.
- Update `README.md` when commands, behavior, dependencies, or scope change.
- Record actual work and verification in `docs/03-BUILD/BUILD_LOG.md`; do not invent model usage or test results.
- Add meaningful tests for deterministic rules and API behavior during the Test stage, and record the actual commands and results.
