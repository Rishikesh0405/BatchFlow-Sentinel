# MVP Specification

This is a proposed build specification. It is not user-validated and is not implemented.

## Primary scenario

At a fictional financial services company, an expected inbound settlement file has not appeared by its configured deadline. A downstream validation and settlement job is waiting. The supplied synthetic event stream contains some observations (for example, schedule expectation and job wait state) but may not contain transfer-system evidence. The system must explain what is known and explicitly say what is not known; it must not invent why the file is absent.

## User-facing outcomes

1. View a list of synthetic incidents with status, workflow name, event time, and reason detected.
2. Open an incident detail page with expected file contract, timeline, rule results, source evidence, and configured dependency chain.
3. Distinguish observed facts from hypotheses and unknowns in the investigation summary.
4. Inspect evidence used by each fact and AI statement.
5. Review diagnostic checks and recovery guidance as inert, approval-gated suggestions.
6. Record a simulated approve/reject decision with actor label, timestamp, rationale, and action preview.

## Initial synthetic entities

- **Workflow:** named business process with versioned schedule and dependency edges.
- **File expectation:** expected pattern, source label, arrival window, minimum non-empty rule, and optional checksum/size contract.
- **Evidence event:** stable ID, source label, event time, ingestion time, event type, sanitized synthetic attributes, and scenario ID.
- **Rule result:** deterministic rule ID/version, pass/fail/unknown status, evidence IDs, and evaluated time.
- **Incident:** severity, state, title, workflow ID, triggered rules, timestamps, and linked evidence.
- **Investigation:** model/provider metadata when used, structured claims, certainty class, evidence IDs, and unknowns.
- **Approval record:** proposal ID, action preview, approver label, decision, rationale, and time. No executor/action-result field is needed in the MVP because no action runs.

## Boundaries

**Included:** a curated synthetic data set; deterministic missing/late-file detection; incident timeline; one dependency chain; evidence-linked AI summary; fixed read-only diagnostic guidance; approval simulation.

**Deferred:** live MFT/scheduler/database/ITSM integrations; uploaded customer logs; autonomous or human-triggered external action execution; arbitrary SQL/shell construction; multi-provider selection; multi-agent orchestration; private-data RAG; alert delivery; multi-tenant administration; billing; enterprise SSO; compliance claims.

## Acceptance examples

| Input condition | Deterministic result | AI behavior expectation |
|---|---|---|
| Arrival deadline passed; no arrival event supplied | Missing/late expectation rule fails with the expectation ID and evaluated time | Say no arrival event is present in supplied evidence; do not claim source outage or transfer failure |
| Arrival event exists before deadline | File-arrival rule passes | Do not claim file is missing; summarize supplied facts only |
| Two arrival events match a duplicate key | Duplicate rule fails and lists both event IDs | Do not infer whether either copy was processed unless processing evidence is supplied |
| Empty file event is explicitly supplied | Empty-file rule fails | Refer only to explicit size/record-count evidence |
| Evidence events conflict or have different timezones | Mark conflict/unknown; retain source timestamps | Describe conflict and ask for clarification; do not choose a cause silently |
| Model returns a non-existent evidence ID | API rejects or flags the invalid claim; no unsupported fact is presented as confirmed | Must not gain authority from valid JSON shape alone |
| Model service times out | Incident and evidence remain available; summary marked unavailable | No retry loop or action triggered implicitly |

## Initial success measures

Proposed product checks for a later usability evaluation: operator can find the incident's triggering rule and supporting evidence within a short walkthrough; users correctly identify which claims are confirmed vs hypothetical; no test case presents a fabricated evidence reference as a confirmed fact. Set numeric thresholds with the owner before the evaluation.
