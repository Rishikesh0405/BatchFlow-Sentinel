# Security and AI Safety Plan

Planning guidance for the synthetic MVP. This is not a security certification or production threat assessment.

## Assets and trust boundaries

- **Assets:** synthetic workflow definitions, evidence events, incident summaries, user/session identity if later added, provider credentials, and approval history.
- **Trust boundaries:** browser ↔ API; API ↔ model provider; future API ↔ PostgreSQL/auth; future import/integration connectors ↔ normalized evidence.
- **Untrusted input:** all logs, filenames, file metadata, event attributes, user notes, and model output. Prompt injection inside evidence must be treated as data, not instructions.

## Threats and controls for MVP

| Threat | MVP control |
|---|---|
| Model hallucinates cause, file metadata, or impact | Deterministic status; constrained evidence bundle; claim type + evidence IDs; backend reference validation; missing-evidence behavior in evaluation cases |
| Prompt injection embedded in a log/event | Label evidence as untrusted quoted data; system instruction gives no authority to event text; model has no tools; output validation and length bounds |
| API key or service secret leaks | Server-side environment variables only; `.env.example` contains names/placeholders; ignore local secrets; never expose privileged key in frontend bundle |
| Sensitive data sent to an external model | Synthetic data only; no production imports; confirm provider data retention and terms before any non-synthetic use |
| Dangerous recovery command is executed | No execution endpoint, shell connection, or write-capable tool; display commands as inert text only |
| Unauthorized incident or approval access (future hosted mode) | Authentication at API boundary; server-side authorization for each object and action; database least privilege and RLS where appropriate; test cross-user access |
| Audit history is edited or missing | In MVP, append-only UI/domain event design; before production, define server-side immutable/tamper-evident storage and retention controls |
| Stale/conflicting evidence yields wrong cause | Preserve source/observed/ingested timestamps; explicit unknown/conflict status; do not resolve conflict by model preference |

## AI request and response boundary

1. Server assembles the minimum evidence necessary for one incident investigation.
2. Evidence is serialized with stable IDs, source, timestamp, and typed attributes; no credentials or raw secrets.
3. Model produces a bounded structured object with summary, facts, hypotheses, recommendations, unknowns, and evidence references.
4. Server verifies schema, size limits, allowed claim categories, and all evidence IDs.
5. Client displays provenance and separates claims by class. The model cannot call internal tools or change incident state.

Use a provider's structured output feature only as a syntax/shape constraint. The API's evidence validation and deterministic rules remain necessary.

## Approval design, before any future execution feature

An action proposal must specify exact target, parameters, expected preconditions, predicted impact, idempotency behavior, reversibility/rollback, expiration, requester, approver, and an audit record. Authorization must be enforced server-side and checked again at execution time. The MVP models approval only and never performs the action. Any later executor requires a separate threat review and explicit owner approval.

## Release gates

- No real or employer data in fixtures, screenshots, or evidence packs.
- No secrets in source, docs, or browser bundle.
- AI failure does not suppress deterministic incidents.
- Invalid evidence references cannot be shown as confirmed claims.
- Prompt injection, empty evidence, conflicting timestamps, malformed model output, and provider timeout are included in the later evaluation plan.
- Hosted demo remains synthetic and clearly labeled; production readiness is not implied.
