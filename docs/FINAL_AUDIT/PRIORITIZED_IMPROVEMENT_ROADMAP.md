# Prioritized improvement roadmap

Effort scale: **S** up to 1–2 focused days; **M** several days; **L** roughly 1–2 weeks; **XL** multi-week or architecture-dependent. Estimates are directional, not delivery commitments.

## P0 — before any shared/public deployment

| ID | Issue and evidence | Why it matters | Recommended solution / likely files | Effort | Acceptance criteria |
|---|---|---|---|---|---|
| P0-01 | No authentication/authorization on all API routes (`backend/batchflow_sentinel/api.py`); deployment plan itself blocks public exposure. | Anyone who can reach the API can read data or record approval simulations; CORS is not auth. | Keep local/private, or define and implement auth + per-action authorization before hosting. Likely `api.py`, new auth module, frontend API client, deployment config, security tests. | L–XL | Unauthenticated requests rejected; ownership/role checks enforced and tested; private deployment access policy documented. |
| P0-02 | No selected GitHub remote, hosted CI run, license, or deploy target (`git remote -v` empty; no `LICENSE`). | Required challenge delivery and source-release clarity are not complete. | Owner chooses destination, visibility and license; review/commit intended work; push; verify Actions; capture release link. No code change can choose these owner decisions. | S owner decisions + M execution | Public/private repo URL recorded, approved license present if public, CI run green on submitted commit, release URL recorded if hosted. |

## P1 — high-value before final challenge submission

| ID | Issue and evidence | Why it matters | Recommended solution / likely files | Effort | Acceptance criteria |
|---|---|---|---|---|---|
| P1-01 | Core file/job monitoring, incident management, persistence and multi-scenario configuration are absent; fixture is fixed in `fixtures.py`. | Product is currently a demo, not continuous monitoring; labels can overstate operational scope. | Either submit with explicit synthetic prototype framing, or build one narrowly scoped ingestion adapter and persisted expectation/incident lifecycle after design approval. `fixtures.py`, domain, API, UI. | M for bounded demo scenarios; L–XL for real source + persistence | Source and freshness are explicit; create/update/history flows have deterministic tests and no fake live feed. |
| P1-02 | AI validation confirms IDs exist, not that evidence entails the claim; summary is uncited. `investigation.py`, `App.tsx`. | A plausible but unsupported model statement can pass validation and appear confirmed. | Add claim-to-evidence evaluation cases, semantic support review, cited summary design, and unsupported-claim rejection/labeling. | M | Evaluation set catches unrelated citation and unsupported root cause; no unsupported statement shown as confirmed. |
| P1-03 | No repeatable provider E2E/performance test; exact successful HTTP status/latency are unavailable. | One screenshot supports a success but cannot establish reliability, cost, or p95 latency. | Add a manual/opt-in smoke command that records redacted status, request ID, duration, model and token usage only when returned; no live secret in CI. | S–M | At least multiple recorded real runs or explicit failure records; latency/cost statements tied to response metadata. |
| P1-04 | Approval simulation is in-memory, actor is hard-coded, and not an audit trail. | Users may interpret approval as durable or attributable. | Keep the “simulation only” label or design durable identity/audit storage before operational use. `approvals.py`, API, UI. | M for durable demo; L for secured audit workflow | Restart behavior, actor identity, decision trail and authorization are explicit and tested. |
| P1-05 | Frontend request can wait through 3 calls × 60 seconds; no abort or explicit per-request deadline. | Long waits degrade perceived reliability and users cannot cancel. | Add visible elapsed/wait guidance and a deliberate overall request budget/cancellation semantics, while preserving backend retries. `App.tsx`, API client. | S–M | Slow request UI stays responsive, cancellation behavior is tested, late responses do not overwrite new state. |
| P1-06 | Evidence summary is stale; eight-stage evidence has missing original prompts/metadata and no repo screenshot/hosted CI. | Judges may not be able to distinguish documented work from missing proof. | Update summary from stage files, keep Not available fields, add current user-provided screenshot only if owner wants it stored, and attach hosted CI artifact. | S | Summary dates/results agree with files and Git; no fabricated historical fields. |
| P1-07 | API has no rate limiting for user-triggered Gemini. | Shared access could cause unwanted provider cost or abuse. | Keep private/local; add per-user request limit and per-incident idempotency after auth is defined. | M | Authenticated limit is enforced and returns a safe retry-after response; quota is not retried. |

## P2 — useful after evidence and user discovery

| ID | Improvement | User problem / measurement | Approach / likely files | Effort |
|---|---|---|---|---|
| P2-01 | Synthetic scenario runner and reports | Reproducible demos for success, late, duplicate, empty, and unknown cases; measure scenario coverage and demo completion. | Select scenario fixtures by ID and share deterministic API contract; keep source labeling. `fixtures.py`, API, tests, UI. | M |
| P2-02 | Dependency impact | Operators need to know downstream scope; measure impacted nodes accurately per incident. | Derive from configured dependency graph and state evidence, not hard-coded list. | M |
| P2-03 | Recurrence, MTTD, MTTR | Operations leaders need repeat pattern and time-to-action; only meaningful with retained history. | Define event timestamps and incident state transitions, then calculate formulas. | L |
| P2-04 | Responsive/accessibility verification | Keyboard and mobile users need reliable access. | Add browser E2E/a11y checks and widths 320/375/768/1280. | M |
| P2-05 | Dependency/security automation | Owners need reproducible supply-chain visibility. | Add CI advisory/dependency and secret scans with reviewed policies. | S–M |

## P3 — defer until validated

- Multi-agent investigation: no demonstrated benefit for the single synthetic incident.
- Database mismatch checks, broad connectors, automated recovery, general alerting, and multi-tenant analytics: require validated users, access/data contracts, and additional threat review.
- Competitive claims and market sizing: current research is desk-based; do customer discovery and incumbent workflow comparison before making claims.

## Recommended order

1. Document prototype scope and close evidence summary gaps (P1-06).
2. Decide source repository, license, and visibility; get hosted CI evidence (P0-02).
3. Keep it local/private until access control is designed (P0-01).
4. Strengthen semantic AI evaluation and measure a repeatable provider path (P1-02, P1-03).
5. Validate the target workflow with practitioners before expanding sources/lifecycle (P1-01).
6. Improve approval persistence, request wait/cancel behavior, and accessibility against measured usage (P1-04, P1-05, P2).
