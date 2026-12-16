# Initial Risk Register

Likelihood/impact ratings are preliminary planning judgments, not measured probabilities.

| ID | Risk | Likelihood / impact | Early mitigation | Owner / trigger |
|---|---|---|---|---|
| R1 | Existing MFT and workload automation vendors already meet the target users' needs, including AI-assisted investigation. | High / High | Interview users about installed tools; test one real workflow with sanitized evidence; avoid unsupported competitor claims. | Product / discovery |
| R2 | AI invents a cause, file property, log line, or downstream impact. | Medium / Critical | Keep detection deterministic; constrain AI to supplied evidence; require evidence references; separate hypotheses; evaluate adversarial/missing-evidence cases. | AI / before AI MVP |
| R3 | Recovery guidance causes duplicate processing, data loss, or unsafe operational changes. | Medium / Critical | Read-only first; no execution in MVP; action preview, authorization, approval, idempotency and rollback design before any execution feature. | Security/operations / before action integration |
| R4 | Logs or metadata sent to a model provider expose sensitive information. | Medium / Critical | Synthetic data only in demo; data minimization/redaction; provider review and retention policy before real use. | Security / before real data |
| R5 | Integrations lack consistent identifiers, timestamps, or expected-file contracts. | High / High | Define a canonical evidence schema; show source and missing/conflicting fields; start with curated fixtures. | Architecture / integration planning |
| R6 | AI-generated SQL or shell commands are copied and run unsafely. | Medium / High | Keep drafts non-executing; label scope and risk; use read-only examples; require human review. | Product/security / before command feature |
| R7 | Multi-agent orchestration and multiple model providers inflate cost, latency, complexity, and failure modes before product value is proven. | High / Medium | Start with deterministic rules and a single structured investigation call; benchmark before adding routing or agents. | Architecture / Stage 02 |
| R8 | Product scope expands to scheduler, MFT, observability, ITSM, RAG, and remediation replacement. | High / High | Anchor MVP around one incident journey and defer integrations/features until user evidence justifies them. | Product / continuous |
| R9 | Financial-services framing is mistaken for compliance readiness or encourages real sensitive data in demos. | Medium / High | Use clearly fictional company and synthetic records; avoid compliance claims; document demo boundaries. | Project owner / demo review |
| R10 | Public repository or evidence pack contains secrets, personal data, or fabricated Codex/test evidence. | Low / Critical | Secret scanning and review before publishing; record only actual prompts/capabilities/results; no public release without owner approval. | Project owner / before ship |
| R11 | Product lacks measurable value compared with current manual workflows. | Medium / High | Establish baseline with interviews and task walkthroughs; measure evidence assembly and diagnosis outcomes in usability tests. | Product / discovery |
| R12 | Workspace has no Git repository/history yet, limiting traceability and challenge submission readiness. | Confirmed / Medium | Treat repository initialization and meaningful commits as a later planning/shipping decision; do not initialize during Understand-only stage. | Project owner / Stage 02 or Ship |

## Highest-priority unknowns

1. Which user segment has a recurring, costly investigation gap?
2. What data can be accessed safely and with what deployment model?
3. Which incumbent products already provide the desired workflow context?
4. What approval, audit, and separation-of-duties controls are required?
5. What measurable result would justify continued investment?
