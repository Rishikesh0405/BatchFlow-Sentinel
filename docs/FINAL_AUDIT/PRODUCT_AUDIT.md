# Product audit

## Current product boundary

The actual product in this repository is a single-scenario, local synthetic demo. `backend/batchflow_sentinel/fixtures.py` defines one fictional overdue inbound settlement file, two evidence events, three dependency stages, and a fixed evaluation timestamp. The React incident desk visualizes this fixture through the API. The README and `AGENTS.md` correctly disclose that it has no production connectors, database, authentication, or recovery executor.

## Feature status

| Capability | Status | Code evidence / limitation |
|---|---|---|
| Configure expected files and deadlines | Not implemented as user functionality | One `FileExpectation` constant in `fixtures.py`; no create/update endpoint or configuration UI. |
| Missing/late arrival detection | Implemented for fixture/domain inputs; no live monitoring | `evaluate_file_rules` compares matching `file.arrived` events and deadline. |
| Duplicate file detection | Rule implemented and unit-tested | Counts matching arrival events in a supplied event list. Fixture currently has no arrival event. |
| Empty-file detection | Rule implemented and unit-tested | Checks `size_bytes == 0` when an arrival event exists. |
| Invalid-file/schema/content validation | Not implemented | No file contents, schema, checksum, naming policy, or metadata validation pipeline. |
| File monitoring / evidence collection | Synthetic-data-only | Two immutable in-code events; no watcher, connector, ingestion API, or evidence store. |
| Processing job monitoring / failed jobs | Not implemented as a feed | One synthetic `job.waiting_for_file` event; UI correctly says failed jobs are “Not reported.” |
| Database record mismatch checks | Not implemented | No database connection or comparison logic. |
| SLA breaches | Partially implemented | One arrival deadline rule only; no configurable SLA policies, timers, or service-level aggregation. |
| Pipeline dependencies | Fixture visualization only | Three static dependency rows; no workflow graph configuration or observed execution state feed. |
| Incident create/update/resolve/history | Not implemented | List/detail return one fixture; no incident mutation/lifecycle endpoints or persistence. |
| Evidence timeline/library/rule checks | Implemented over synthetic fixture | API detail derives the views from the same two events and deterministic rules. |
| AI investigation | Optional Gemini integration; user screenshot shows one success | User-triggered Interactions request, structured schema, evidence-ID validation; no repeatable live evaluation or exact HTTP trace in the audit evidence. |
| Human approval / retry proposal | Simulated only | POST appends a local in-memory record with hard-coded actor; `execution_enabled` is false. Lost on process restart. |
| Recovery/resolution | Not implemented | No executor, job retry, or state transition. |
| Responsive interface and themes | Implemented in frontend | CSS breakpoints and persisted light/dark toggle; no browser-based accessibility or responsive test suite. |

## Biggest product gaps

1. The name and intended workflow suggest continuous monitoring, while the code currently evaluates one fixed fixture on request.
2. The incident lifecycle stops at an in-memory decision; it cannot resolve or retain operational history.
3. The target workflow is narrow and specific, but no operational file or scheduler source can currently supply real evidence.
4. Product benefit is not measured: no detection time, evidence-assembly time, recurrence, impact, or resolution metrics exist.
5. Several UI summaries use accurate caveats, but a demo operator can still mistake fixture-backed “pipeline health” or source counts for broad monitoring coverage.

## Differentiation

Existing repository desk research documents MFT, workload automation, and observability products that already provide overlapping transfer, job, alert, SLA, audit, or telemetry features. The defensible hypothesis is an evidence-first incident workbench for an expected business file, correlating cross-system evidence and keeping facts, unknowns, and human-approved actions separate. That wedge is not validated with target users or hands-on incumbent-product comparisons. No claim that named competitors lack these capabilities is warranted.

## Product recommendations

- Keep the first release focused on a single end-to-end evidence contract: expected file, arrival/validation events, deterministic result, impact, and decision record.
- Add a small synthetic scenario runner first, so users can demonstrate late, duplicate, empty, and successful files without presenting them as live feeds.
- Before adding connectors, validate the incident evidence contract and target users with sanitized workflows.
- Add persistence and incident lifecycle only after defining ownership, authorization, retention, and audit requirements.
- Defer MTTD/MTTR and recurrence analytics until real event history and clear timestamp semantics exist.

## Acceptance criteria for the next product increment

- Each surfaced status says whether it comes from fixture, configured source, or a real feed.
- At least the supported file scenarios have deterministic test vectors and evidence provenance.
- An operator can distinguish detected incident, investigation, proposed decision, approved simulation, and resolved state without implying execution.
- Any metrics have an explicit source and formula; unavailable data is labeled unavailable.
- A demonstration can run from documented commands and shows both success and provider-disconnected states.
