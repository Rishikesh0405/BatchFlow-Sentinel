# Codex Evidence Pack Index

The current root-level evidence pack is [`CODEX_EVIDENCE/`](../../CODEX_EVIDENCE/EVIDENCE_SUMMARY.md). Its eight stage folders and summary are the maintained index for actual prompts, outputs, metadata, decisions, and known evidence gaps. This older docs-level index is retained for compatibility with existing links and points to the historical lifecycle reports below.

This index points to evidence recorded from actual project work. It does not claim screenshots, external model calls, remote GitHub activity, or deployment evidence that was not captured.

| Lifecycle stage | Evidence |
|---|---|
| 01 Understand | Discovery documents in [`docs/01-UNDERSTAND/`](../01-UNDERSTAND/). |
| 02 Plan | Plan, technology decisions, safety, and verification plans in [`docs/02-PLAN/`](../02-PLAN/). |
| 03 Build | [`BUILD_LOG.md`](../03-BUILD/BUILD_LOG.md); implementation is in `backend/` and `web/`. |
| 04 Test | [`TEST_REPORT.md`](../04-TEST/TEST_REPORT.md) records backend, frontend, and production build results. |
| 05 Review | [`REVIEW_REPORT.md`](../05-REVIEW/REVIEW_REPORT.md) records review findings and the post-fix backend run. |
| 06 Document | [`DOCUMENTATION_REPORT.md`](../06-DOCUMENT/DOCUMENTATION_REPORT.md), [`USER_GUIDE.md`](../06-DOCUMENT/USER_GUIDE.md), and [architecture diagrams](../diagrams/ARCHITECTURE_DIAGRAMS.md). |
| 07 Ship | [`RELEASE_READINESS.md`](../07-SHIP/RELEASE_READINESS.md) records local preflight results. No remote, published release, or deployment evidence exists. |
| 08 Automate | [`Stage 08 status`](../08-AUTOMATE/README.md), [automation report](../08-AUTOMATE/AUTOMATION_REPORT.md), and [CI workflow](../../.github/workflows/ci.yml). Local checks are recorded; no GitHub-hosted run exists. |

## Evidence limits

- No browser screenshots or screen recordings have been captured in this pack.
- The AI provider was not called live; tests use mocked provider behavior.
- Git history is local. No GitHub remote, pull request, push, or deploy is recorded.
- Model label and exact reasoning-effort availability are described in the lifecycle reports; unavailable settings are not inferred.
