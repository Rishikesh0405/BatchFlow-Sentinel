# Verification and Release Plan

This document plans verification and release work. No application tests have been added or run in Stage 02.

## Verification layers

| Layer | Planned checks | Intended tool |
|---|---|---|
| Domain rules | Expected/late, duplicate, empty, corrupt/integrity failure, missing event, timezone boundary, conflicting source evidence | Pytest |
| API contracts | Valid response shape, rejected invalid evidence IDs, input bounds, unknown incident, AI timeout/failure behavior | FastAPI test client + Pytest |
| AI evaluation | Grounded facts, no unsupported claims, explicit unknowns, injection in log text, malformed response, provider failure, versioned golden synthetic cases | Deterministic rubric + recorded structured outputs; manual review initially |
| Frontend logic | Evidence link navigation, sorting by time, fact/hypothesis labels, loading/error states | Vitest |
| End-to-end | Open missing-file incident, inspect evidence, review downstream dependency, record simulated rejection/approval | Playwright |
| Security review | Secret handling, CORS, request limits, unsafe content rendering, authorization if introduced, no action endpoint | Manual review and automated checks chosen during build |
| Accessibility/usability | Keyboard navigation, labels, contrast, screen-reader semantics, operator task walkthrough | Manual checklist and user observation |

## AI quality measures

For a small, version-controlled synthetic evaluation set, record: claim-to-evidence validity, unsupported factual claims, correct unknown handling, deterministic status consistency, schema validity, provider failure behavior, latency, and estimated cost. Set pass thresholds with the owner before tuning prompts. A passing schema check alone is not a quality result.

## Documentation and evidence capture

At each lifecycle stage record the actual task prompt, tools/capabilities used, model identifiers and reasoning-effort only when the environment exposes them, files changed, human decisions, and actual verification output. Mark unavailable telemetry as unavailable. Screenshots and Codex evidence must be captured from real UI/application states; never create placeholder evidence that could be mistaken for actual use.

## Repository and ship sequence

1. Confirm repository name, public/private intent, local Git initialization, and author identity.
2. Add repository hygiene (`.gitignore`, `AGENTS.md`, README, license decision, dependency locks) before implementation is committed.
3. Create small feature branches and meaningful commits after the local history exists; never push, merge, publish, or deploy without owner approval.
4. Add CI for lint/type checks and unit tests with no secrets. Add API/integration and E2E workflows after the relevant code and infrastructure exist.
5. Use synthetic seed data only in public fixtures and hosted demo; configure secrets in host settings, not repository files.
6. Review security, docs, dependency advisories, and deployment boundary before proposing a release.

## Release readiness criteria

- Clean checkout can install dependencies and run the documented demo.
- All required automated checks exist and actual results are recorded.
- README matches the application and documents environment variables with placeholders.
- The demo uses synthetic data, reports known limitations, and exposes no privileged key.
- AI outputs show provenance and unknowns; no command/action executes.
- Codex Evidence Pack reflects real lifecycle work.
- Owner separately approves public repo changes, push/merge, and deployment.
