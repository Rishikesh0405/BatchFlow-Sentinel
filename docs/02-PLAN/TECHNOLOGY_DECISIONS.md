# Technology Decisions

**Decision status:** recommendations for owner review before implementation. Current product documentation was consulted on 2026-12-16; recheck versions and compatibility when creating lockfiles.

## Recommended stack

| Area | Recommendation | Purpose / trade-off |
|---|---|---|
| Frontend | React + TypeScript + Vite | Familiar component model, typed UI contracts, and a lean client build. Vite documents React and TypeScript templates ([Vite guide](https://vite.dev/guide/)). The workspace has no code yet, so this remains a recommendation. |
| Styling | Tailwind CSS if the owner wants utility-first styling; otherwise keep CSS simple | Tailwind can speed consistent UI work but is not a product capability. Do not add a component system just for appearance. |
| Workflow graph | React Flow only for an interactive dependency graph | Useful for selectable/inspectable workflow nodes and edges. Start with a simple list if a graph does not improve the incident task. |
| Charts | Recharts only when a specific time-series/trend view exists | No chart requirement for the initial incident journey; omit from first dependency set. |
| Backend | Python + FastAPI + Pydantic | Typed request/response validation and OpenAPI documentation are useful for the evidence and incident contract ([FastAPI request body docs](https://fastapi.tiangolo.com/tutorial/body/), [type hints](https://fastapi.tiangolo.com/python-types/)). Keep deterministic checks as ordinary Python domain functions. |
| Persistence | PostgreSQL when persistence is needed; define migrations before storing incidents | Relational constraints suit workflows, evidence references, approvals, and audit records. Keep the initial demo fixture-driven if that accelerates learning. Avoid adding a second database. |
| Authentication | No auth for local fixture-only demo; Supabase Auth if hosted multi-user data is introduced | Auth adds account/session and authorization design work. If selected, validate JWTs at the API boundary and apply least-privilege access; use RLS as defense in depth where applicable. Supabase documents Auth/JWT and RLS integration ([Auth docs](https://supabase.com/docs/guides/auth), [RLS docs](https://supabase.com/docs/guides/database/postgres/row-level-security)). Never expose service-role secrets to the browser. |
| AI | One provider behind a small server-side interface; OpenAI first only if owner confirms provider/key availability | Keeps initial behavior testable without building a router. OpenAI Structured Outputs can constrain response shape ([guide](https://developers.openai.com/api/docs/guides/structured-outputs)); schema adherence does not prove factual grounding, so validate every evidence ID in application code. |
| Gemini | Defer | A second provider doubles integration, evaluation, secrets, and failure handling. Add only after a concrete portability or comparison goal. |
| Multi-agent orchestration | Defer | The named “agents” can first be represented as deterministic investigation modules and a single summarization call. Multiple autonomous agents add coordination and verification burden without validated benefit. |
| RAG / embeddings | Defer | No private runbook corpus or retrieval problem has been confirmed. Curated synthetic evidence is sufficient for initial grounding.
| Tool calling | Defer external tools and execution | The investigation API should receive an evidence bundle and return structured guidance. Do not give the model database, shell, or recovery tools in the MVP.
| Testing | Pytest for Python domain/API; Vitest for UI logic/components; Playwright E2E for the primary incident journey | Separate fast unit checks from API and browser flow. Add only after code exists; this document defines strategy, no tests were added or run. |
| Hosting | Vercel for static frontend and Render for FastAPI as a candidate challenge deployment | Familiar managed hosting can reduce setup work. Verify region, secrets, CORS, networking, free-tier behavior, and data terms before using hosted data. Use synthetic data in public demo. |

## Key architecture decisions (provisional ADRs)

### ADR-01: deterministic monitoring is authoritative

Rule functions compute statuses from explicit events, file expectations, schedule windows, and rule versions. The model can summarize these outputs but cannot set or override detection status.

### ADR-02: model claims carry evidence IDs

The response schema should carry claim class (`fact`, `hypothesis`, `recommendation`, `unknown`) and zero or more supplied evidence IDs. The API verifies IDs against the request's evidence set; unverified claims are omitted or visibly downgraded. Structured output is a shape constraint, not a truth guarantee.

### ADR-03: no execution capability in MVP

Diagnostic SQL/Linux snippets are inert display text. Approval is simulated in the incident history. There are no outbound command, database mutation, rerun, or file operation tools.

### ADR-04: persistence and auth follow the demo boundary

Begin with local synthetic fixtures. Add PostgreSQL and authentication when persistence, hosted sharing, or user-specific data is required. When introduced, authorization checks belong in FastAPI, with database policy defense in depth.

## Integration and skill inventory (checked 2026-12-16)

- **Available in current session:** web research; Codex app helper tools; OpenAI Platform key/setup tools; local filesystem and shell. The plugin catalog lists OpenAI Developers as installed/enabled.
- **Catalog results, not installed:** GitHub, Supabase, Firecrawl, Floot, and Superpowers were listed as available options. GitHub would help later with repository/PR/CI workflows; Supabase could help later with database/auth administration; Firecrawl could help with broader documentation research. None is needed to finish the current planning docs; none was installed.
- **No dedicated integration surfaced in the current tool inventory:** Gemini API, PostgreSQL query/admin, pytest/Vitest runner, or production monitoring connector. Shell-based tools can be evaluated once implementation exists.
- **Skills visible in the environment:** frontend app builder; React, shadcn, testing/debugging, Supabase/Postgres and Stripe guidance; documents; OpenAI docs; image generation; presentations, PDFs, and spreadsheets; plugin management and visualization; generic onboarding and pet skills. No project-specific architecture/API/security/release skill was found in the available skill list.
- **Plan:** defer creating reusable project-specific skills until repeated work patterns emerge. Do not install plugins without a separate owner decision.

## Decision triggers

Revisit React Flow if dependency navigation is a key test outcome; PostgreSQL/Auth if hosted persistence is approved; Gemini if the owner requires cross-provider evaluation; RAG when a documented runbook corpus exists; deployment after the privacy and demo-data boundary is accepted.
