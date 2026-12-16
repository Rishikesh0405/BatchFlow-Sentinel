# Non-Functional Requirements (Discovery Baseline)

Proposed quality attributes for planning. Targets and deployment claims need validation before they become commitments.

## Security and privacy

- **NFR-01:** Use synthetic data in the demo and tests; prohibit secrets and production/customer data in checked-in examples.
- **NFR-02:** Treat logs, filenames, SQL, and command text as potentially sensitive and untrusted input.
- **NFR-03:** Apply least privilege and separate read-only investigation from any future write-capable integration.
- **NFR-04:** Require explicit authorization and human approval for state-changing operations; log the decision.
- **NFR-05:** Define retention, deletion, encryption, secret handling, and AI-provider data policies before real integrations.

## Reliability and correctness

- **NFR-06:** Deterministic monitoring outcomes must be reproducible from the same inputs and rule versions.
- **NFR-07:** AI output must not be the source of truth for event existence, file properties, database records, or incident status.
- **NFR-08:** Clearly represent missing, stale, conflicting, or unavailable evidence.
- **NFR-09:** A failed or unavailable AI service must not prevent deterministic incident detection or evidence viewing.

## Explainability and auditability

- **NFR-10:** Each generated factual statement should reference source evidence or be marked unsupported/unknown.
- **NFR-11:** Preserve model/provider/version and prompt/config metadata where permitted and useful, without recording secrets or unnecessary payloads.
- **NFR-12:** Preserve incident decisions and approval history in a tamper-aware audit design before production use.

## Usability and performance

- **NFR-13:** An operator should reach the evidence supporting an incident conclusion in a small number of interactions; validate through usability sessions.
- **NFR-14:** Keep incident views responsive for the defined demo dataset; set numeric latency and scale targets only after workload assumptions are known.
- **NFR-15:** Present timestamps with timezone and source context; avoid ambiguous local-time interpretation.

## Operability and portability

- **NFR-16:** Provide local setup and repeatable synthetic fixtures for a runnable demo.
- **NFR-17:** Make integration failures visible without silently dropping evidence.
- **NFR-18:** Document limitations, configuration, and supported versions.

## Validation needed

Define intended deployment model, user and incident scale, availability target, data residency, retention period, authentication model, recovery-action threat model, and accessibility target in Stage 02 before selecting production architecture.
