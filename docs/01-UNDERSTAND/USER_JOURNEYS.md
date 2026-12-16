# User Journeys

These are proposed journeys for discovery and MVP design, not observed user research.

## Journey A: investigate a missing inbound file

1. **Notice:** Priya sees that a scheduled batch is waiting or a file-arrival deadline has passed.
2. **Establish expectation:** She checks the workflow's configured filename pattern, source, expected window, and file contract.
3. **Inspect observations:** The system shows the deterministic monitor result and available transfer events. If no source telemetry exists, it says that arrival is unobserved rather than claiming why.
4. **Trace process:** She reviews dependent jobs and downstream business processes that are waiting.
5. **Investigate:** AI summarizes only supplied events, links each factual claim to its evidence, and lists hypotheses separately with confidence and missing evidence.
6. **Choose next step:** The interface suggests read-only checks first. A retry or other state-changing action requires an authorized human approval.
7. **Handoff and close:** The operator records the decision, outcome, and evidence in an incident timeline.

## Journey B: investigate a validation failure

1. A completed file-processing step reports a specific validation error.
2. The operator opens the incident and checks the source file identity, schema/rule version, counts, and validation output available in the synthetic dataset.
3. The system connects this result to the workflow stage and downstream dependencies.
4. An AI summary explains the observed rejection and suggests additional diagnostic questions; it does not invent offending records.
5. The operator selects an approved remediation path or escalates; no data correction is applied automatically.
6. The incident record preserves evidence references, approval, and final disposition.

## Experience requirements

- Always show event time, source, and provenance where available.
- Distinguish “not present in supplied evidence” from “did not happen.”
- Make hypotheses visibly different from confirmed facts.
- State when downstream impact is configured/known versus inferred.
- Display the approval owner and action preview before any state change.
- Keep raw sensitive payloads out of AI prompts by default; synthetic demo data only.
