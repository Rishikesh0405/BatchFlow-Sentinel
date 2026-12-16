# Target Users and Initial Segment

## Initial segment hypothesis

Mid-sized and large organizations whose business processes depend on recurring file deliveries and scheduled batch jobs, initially illustrated with synthetic financial-services workflows. This segment is a starting hypothesis, not a selected go-to-market market. Financial services offers understandable examples of time-sensitive, auditable data exchange, but would also impose high security, reliability, and procurement expectations.

## User groups

| Group | Needs | Likely concern |
|---|---|---|
| Batch / production operations analyst | Detect late or failed runs, inspect events, follow runbooks, hand off incidents | Alert noise, incomplete evidence, unsafe retries |
| Data operations / pipeline engineer | Connect file arrival, job, schema/quality checks, and downstream dependencies | Inconsistent metadata, integration effort, false conclusions |
| Incident commander / operations lead | Understand scope, assign investigation, communicate status, preserve decisions | Unclear impact, duplicated effort, auditability |
| Platform / security administrator | Control access, integrations, retention, and execution permissions | Data exposure, broad credentials, AI-provider handling |
| Business process owner (secondary) | Know whether a business process is at risk and when to escalate | Technical terminology and uncertain completion estimates |

## Buyer and adoption assumptions

- **Potential champion:** operations or data-platform lead who owns recurring incident response.
- **Potential approver:** IT/platform leadership, with security and risk review for integrations and data handling.
- **Adoption constraint:** teams may already have MFT, workload automation, observability, and ITSM contracts. A new product must demonstrate a clear investigation gap or integrate with existing systems rather than ask teams to replace them.
- **Validation needed:** identify organization size, buying owner, deployment preference, required integrations, and willingness to share even sanitized metadata.

## Deliberately excluded for the demo

Real customer environments and personal or financial data. The demo should use invented company names, identifiers, files, timestamps, logs, and records. No real secrets or internal architecture.
