# Security audit

## Scope and boundary

This is a code/repository review of a synthetic local demo, not a penetration test, formal threat model, or security certification. No production/customer data was used. The existing `AGENTS.md` and safety plan set a clear boundary: synthetic evidence only, no executor, server-side provider secrets, and no public exposure before review.

## Controls verified in code

- `.env` is ignored by Git; `git check-ignore -v backend/.env` resolved to the `.env` rule. `.env.example` contains an empty key placeholder.
- Gemini key is read by backend configuration and is not part of the Vite environment contract.
- Provider diagnostics redact the configured key and common key shapes; public errors use safe category messages.
- CORS is limited to local development origins, with credentials disabled.
- FastAPI validates the approval decision and bounds/strips rationale. Unknown incident IDs return 404.
- React renders strings normally; no `dangerouslySetInnerHTML` was found in `App.tsx`.
- No write-capable recovery executor, shell integration, SQL execution, or external production connector exists.
- Gemini receives only the synthetic fixture, has no tools, and storage is requested disabled.

## High-risk gaps

### Critical before shared/public deployment

- No authentication or authorization on any API route. Anyone who can reach the API can read the incident and submit approval simulations. Local CORS is not an auth boundary.
- Approval actor is the hard-coded label `Local demo operator`; the approval record is process-local memory and not tamper-evident or durable.
- No rate limiting or abuse controls exist for the Gemini endpoint. An attacker who can reach it could trigger provider usage/cost.

### Medium / future production concerns

- The app has no database, backups, retention policy, or deployment secret store configured.
- No structured request correlation/trace middleware or health dependency telemetry exists. Provider diagnostics log selected exception fields, but there is no operational monitoring configuration.
- No explicit maximum request-body size or general security headers are configured. Current endpoints accept a small typed approval body and fixed incident IDs, but future ingestion endpoints would need strict size and schema controls.
- No automated secret scanner or dependency vulnerability scanner is evidenced. Lockfiles are present, but this audit did not run an advisory scan.
- Google Fonts is loaded from an external Google URL in CSS, which makes browser requests to a third party and should be reviewed for a hosted privacy boundary.
- Provider data retention/terms have not been reviewed for any real data. Current safety boundary is synthetic-only.

## Required before release exposure

1. Decide private preview versus public app and document the trust boundary.
2. Implement authentication and server-side authorization before exposing API routes on a shared/public network; protect the approval endpoint separately.
3. Add per-user/tenant ownership checks and request rate limits before allowing model calls from untrusted users.
4. Define durable audit events and retention if approvals or incident history become operational records.
5. Configure server-side secrets only; verify no key enters source, CI artifacts, browser bundles, or logs.
6. Review CORS, host access gate, TLS, security headers, provider data handling, dependency advisories, and backups against the chosen host.

No security issue was “certified absent”; review findings above describe the inspected code and remaining unverified areas.
