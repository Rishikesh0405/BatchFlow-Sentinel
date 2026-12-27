# Stage 02 — Plan

**Status:** planning baseline prepared; implementation has not started.  
**Date:** 2026-12-16.  
**Approval to enter this stage:** user message “continue” after Stage 01 completion.

## Objective

Turn the Stage 01 discovery hypotheses into a small, reviewable plan for a synthetic, evidence-first incident investigation demo. Preserve the project brief's security boundary and challenge goals without treating unvalidated assumptions as product facts.

## Planning decisions

1. Center the first vertical slice on one fictional inbound financial batch incident with deterministic observations and synthetic evidence.
2. Keep incident detection separate from AI summarization. Store/return source evidence IDs so the server can validate references.
3. Start with a single model provider adapter and structured investigation response. Do not build multiple agents, routing, RAG, or model-to-tool execution for the first slice.
4. Keep all SQL and shell guidance as inert text. Do not execute recovery actions in the MVP; show an approval workflow as a reviewable simulation.
5. Build the local demo without sign-in initially. Add PostgreSQL persistence and Supabase Auth only after domain/API contracts and the intended hosted deployment are confirmed.
6. Favor a thin, readable application over a broad technology showcase. Add graph/chart libraries only when the relevant screen requires them.

## Proposed technical shape

```mermaid
flowchart LR
    U[Operator] --> W[React + TypeScript web app]
    W --> API[FastAPI API]
    API --> RULES[Deterministic rule engine]
    FIX[Versioned synthetic fixtures] --> RULES
    RULES --> INC[Incident + evidence references]
    INC --> AI[Single-provider investigation adapter]
    AI --> VALID[Schema and evidence-reference validation]
    VALID --> W
    API -. later: persistence .-> DB[(PostgreSQL)]
    IDP -. later: identity .-> AUTH[Supabase Auth]
    API -. no execution in MVP .-> HUMAN[Approval and action preview]
```

**Flow:** a user selects a seeded scenario; deterministic checks derive incident state from the fixture; the API optionally asks one model to summarize a bounded evidence bundle; the API validates shape and evidence IDs; the UI shows facts, hypotheses, and unknowns with source links. AI unavailability must leave detection and evidence review usable. No production file or database connector exists in this plan.

## Work sequence and review gates

| Order | Planned work | Completion evidence / gate |
|---|---|---|
| 1 | Confirm one primary incident scenario and fictional data contract | Owner approves scenario and required fields |
| 2 | Initialize repository structure and project instructions; decide whether to create Git history now | Owner confirms repo identity/publication boundaries; no remote push without approval |
| 3 | Build deterministic domain model, seeded fixtures, and rule checks | Unit tests cover positive, negative, late, duplicate, empty, and missing-evidence cases |
| 4 | Define API contracts and implement read-only incident endpoints | OpenAPI contract and API tests; malformed input and missing AI are safe |
| 5 | Build incident list/detail UI and timeline; add dependency graph only if needed | User can trace each status/evidence claim; responsive review |
| 6 | Add one AI investigation adapter and schema/evidence validation | Evaluation set covers grounded, conflicting, incomplete, and adversarial inputs |
| 7 | Add approval simulation and audit timeline | No action can execute; decision preview and actor/decision fields are recorded |
| 8 | Documentation, threat review, packaging, and release candidate | Setup works from a clean checkout; security checklist and owner review complete |

These are sequence steps, not calendar estimates. Re-estimate once the owner confirms scope and available time.

## Definition of MVP complete

- A new operator can open a synthetic incident, understand observed facts, inspect evidence, and see known dependencies.
- An AI summary can only refer to supplied evidence identifiers; unsupported statements fail validation or are shown as unverified.
- AI failure does not block deterministic status or raw evidence.
- SQL/shell output is non-executable; there are no production integrations or mutation endpoints.
- Recovery is a review/approval simulation and cannot change external state.
- Setup and test instructions are written, and actual verification results are recorded rather than presumed.

## Decisions applied when Stage 03 was approved

The project owner approved Stage 03 and asked to apply any needed planning changes. The build uses the plan's recommended defaults: missing inbound settlement file as the first incident scenario; batch operations analyst as primary user; local-only demo; fictional data. Local Git initialization was attempted, but workspace permissions denied writing `.git`; no remote or publication action was attempted. Other technical choices remain provisional until the implementation is reviewed.

## Stage 02 evidence record

- **Actual user prompt:** “continue” (the prior user brief specified that explicit approval was required before Stage 02).
- **Capabilities used:** workspace listing/read, Codex plugin catalog search, web research for official technical documentation.
- **Sources consulted (historical):** Vite, FastAPI, initial structured-output provider, Supabase Auth and RLS documentation; links and the later provider decision are recorded in `TECHNOLOGY_DECISIONS.md`.
- **Models/reasoning effort:** Codex model label available in session: GPT-6. Exact reasoning-effort configuration and model IDs for any external API were unavailable; no external model call was made.
- **Files created:** the Stage 02 planning documents in this directory.
- **Verification:** confirmed the workspace was not a Git repository and reviewed the Stage 01 functional/non-functional requirements and risk register. No application tests were run or claimed.
- **Human decisions:** “continue” authorized Stage 02; the later approval authorized Stage 03 and the recommended first-slice defaults above.
