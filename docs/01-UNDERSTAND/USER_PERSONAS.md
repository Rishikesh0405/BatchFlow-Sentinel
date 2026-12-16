# User Personas

These are working personas derived from the project brief. They are not based on completed interviews and should be revised after user research.

## Priya — Batch Operations Analyst

- **Context:** Monitors overnight inbound and outbound batches; follows established operating procedures and escalates unusual failures.
- **Goal:** Quickly determine what happened and what evidence to include in a handoff.
- **Pain hypothesis:** An alert identifies the failed job but not the expected file, preceding transfer, validation result, or downstream wait state.
- **Needs:** Time-ordered events, expected-vs-observed file status, linked job/log/validation evidence, explicit unknowns, safe recommended checks.
- **Trust boundary:** Wants explanations tied to visible evidence; will not accept an AI-generated assertion as proof.

## Dev — Data Operations Engineer

- **Context:** Owns pipeline definitions, file contracts, data checks, and cross-team integrations.
- **Goal:** Identify which stage and dependency caused a pipeline break and whether the failure is recurring.
- **Pain hypothesis:** Evidence uses inconsistent names and identifiers across systems; the engineer reconstructs context manually.
- **Needs:** Workflow graph, event provenance, rule outcomes, searchable incident history, and integration points.
- **Trust boundary:** Expects clear distinction between observed correlation and causal proof; needs reproducible diagnostics.

## Morgan — Operations Lead / Incident Commander

- **Context:** Coordinates responders, tracks business risk, approves operational actions, and communicates incident status.
- **Goal:** Understand scope, owner, decision history, and next action without reading every raw log.
- **Pain hypothesis:** The incident narrative and downstream impact are assembled manually and may be inconsistent across handoffs.
- **Needs:** concise evidence-backed summary, affected workflow/dependency view, approval record, and exportable timeline.
- **Trust boundary:** Requires least privilege, human approval for recovery, and an audit trail.

## Persona validation

Interview practitioners across these roles. Ask them to walk through a recent synthetic or sanitized incident, name the systems used, show what counts as evidence, and identify what actions require approval. Do not request confidential production records.
