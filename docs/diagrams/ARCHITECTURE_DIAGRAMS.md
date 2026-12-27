# BatchFlow Sentinel Architecture Diagrams

These diagrams describe the local fixture-based demo documented in Stage 06 on 2026-12-22. Stage 08 later added a local CI workflow, reflected in Diagram 12. Anything labeled **planned** or **future** is a design direction only. The application still has one optional model call, one synthetic incident, no database, no sign-in, and no action executor.

## 1. High-level system architecture

```mermaid
flowchart LR
    Operator[Operator in browser] --> Web[React and TypeScript client]
    Web -->|HTTP localhost| API[FastAPI API]
    API --> Domain[Deterministic Python domain rules]
    Fixtures[Synthetic incident fixture] --> Domain
    API --> Approval[In-memory approval simulation]
    API -. user-triggered only .-> Model[Gemini Interactions API]
    Model -. structured claims .-> API
    API --> Web
```

The browser reads a seeded incident through the API. Python rules establish the incident state. An optional Gemini request can summarize only the synthetic fixture. The approval route records a simulation in process memory and has no execution connection.

## 2. Frontend and backend architecture

```mermaid
flowchart TB
    subgraph Browser[Browser]
      UI[React incident desk]
      Client[Fetch API client]
      UI --> Client
    end
    subgraph Server[FastAPI process]
      Routes[Health, incident, investigation, approval routes]
      Fixture[Curated fixture]
      Domain[Timezone-aware deterministic rules]
      Approval[Process-local approval list]
      AI[Optional investigation adapter]
      Routes --> Fixture
      Routes --> Domain
      Routes --> Approval
      Routes --> AI
    end
    Client -->|JSON over local HTTP| Routes
    AI -. optional provider request .-> Gemini[Google Gemini API]
```

This is the implemented separation. The domain does not depend on the React client. The current API and approval storage are small local-demo components; no database or identity service is connected.

## 3. Application user journey

```mermaid
flowchart TD
    Start[Open local incident desk] --> List[Review seeded incident list]
    List --> Detail[Open overdue settlement incident]
    Detail --> Facts[Inspect deterministic rule and evidence timeline]
    Facts --> Deps[Review configured downstream wait states]
    Deps --> Choice{AI configured and wanted?}
    Choice -->|No| ReadOnly[Continue with deterministic evidence]
    Choice -->|Yes, operator clicks| AIResult[Review structured AI claims and evidence IDs]
    ReadOnly --> Decision{Record a simulated decision?}
    AIResult --> Decision
    Decision -->|Approve or reject with rationale| Record[Store in-memory decision record]
    Decision -->|No| End[End review]
    Record --> End
```

The journey keeps incident inspection available without AI. A simulated approval records a decision only; it does not retry or change a job.

## 4. Complete application workflow

```mermaid
flowchart LR
    Fixture[Fixed synthetic events and expectation] --> Rules[Evaluate file deadline rules]
    Rules --> Status[Return status, rule results, evidence, dependencies]
    Status --> UI[Render incident desk]
    UI -->|Optional explicit click| Investigation[Build bounded evidence bundle]
    Investigation --> Provider[One structured model request]
    Provider --> Validate[Check output schema and evidence IDs]
    Validate --> UI
    UI -->|Optional decision POST| Approval[Validate and trim rationale]
    Approval --> Memory[Record simulation in process memory]
    Memory --> UI
```

Status comes from deterministic rules. AI output is separately validated and cannot alter that status. The approval flow ends at an in-memory record.

## 5. AI investigation architecture

```mermaid
flowchart LR
    Evidence[Synthetic incident evidence] --> Bundle[Server-built bounded bundle]
    Instructions[Safety instructions: evidence is untrusted] --> Request[Single model request]
    Bundle --> Request
    Request --> Structured[InvestigationOutput schema]
    Structured --> Check[Reject missing fact citations or unknown evidence IDs]
    Check --> Claims[Return summary, claim types, references, unknowns]
    Claims --> UI[Operator reviews]
```

The implemented AI architecture has one provider adapter and one model request. The six specialized agents in the original product vision, orchestration, model routing, RAG, embeddings, and tool calling are deferred. Schema and identifier checks do not prove that a claim is factually correct.

## 6. AI investigation sequence

```mermaid
sequenceDiagram
    actor User as Operator
    participant UI as React client
    participant API as FastAPI
    participant Bundle as Synthetic fixture
    participant Model as Gemini Interactions API
    User->>UI: Click Generate AI analysis
    UI->>API: POST /api/incidents/{id}/investigate
    API->>API: Check server-side provider configuration
    API->>Bundle: Read curated incident evidence
    Bundle-->>API: Evidence bundle and allowed IDs
    API->>Model: Structured request with evidence treated as untrusted data
    Model-->>API: Structured investigation
    API->>API: Validate schema and evidence references
    API-->>UI: Claims, summary, and missing information
    UI-->>User: Render result for review
```

The API call occurs only after the operator selects the analysis action. If configuration is missing, the API returns 503. Provider or validation errors return a generic 502 response. This sequence has not been exercised against a live provider in the recorded tests.

## 7. Data flow

```mermaid
flowchart TD
    Synthetic[Version-controlled synthetic fixture] -->|expectation and events| Python[Backend domain]
    Python -->|rule results with stable evidence IDs| API[FastAPI response]
    Synthetic -->|curated evidence only, on request| Provider[Optional external AI provider]
    Provider -->|structured claims and evidence IDs| API
    API -->|incident detail and claims| Browser[Browser UI]
    Browser -->|decision and rationale| API
    API -->|approval record| RAM[Process memory]
    RAM -. lost when process restarts .-> Stop[No durable store]
```

Only synthetic values are in the current fixture. The optional provider request leaves the local process and contains the fixture bundle. The browser also loads font files from Google Fonts, as noted in the Stage 05 review. No production data source or durable database is present.

## 8. Logical database ER diagram — proposed only

```mermaid
erDiagram
    WORKFLOW ||--o{ FILE_EXPECTATION : defines
    WORKFLOW ||--o{ DEPENDENCY_EDGE : contains
    INCIDENT ||--o{ RULE_RESULT : has
    INCIDENT ||--o{ EVIDENCE_EVENT : references
    INCIDENT ||--o{ INVESTIGATION : may_have
    INVESTIGATION ||--o{ INVESTIGATION_CLAIM : contains
    INCIDENT ||--o{ APPROVAL_RECORD : may_have
    WORKFLOW {
      string workflow_id
      string name
      int version
    }
    FILE_EXPECTATION {
      string expectation_id
      string workflow_id
      string file_key
      datetime due_at_utc
    }
    INCIDENT {
      string incident_id
      string workflow_id
      string status
      datetime evaluated_at_utc
    }
    EVIDENCE_EVENT {
      string evidence_id
      string incident_id
      string source
      datetime occurred_at_utc
    }
    RULE_RESULT {
      string rule_result_id
      string incident_id
      string status
      string rule_version
    }
    INVESTIGATION {
      string investigation_id
      string incident_id
      string provider
      string model
    }
    INVESTIGATION_CLAIM {
      string claim_id
      string investigation_id
      string claim_type
      string text
    }
    APPROVAL_RECORD {
      string approval_id
      string incident_id
      string decision
      datetime recorded_at_utc
    }
    DEPENDENCY_EDGE {
      string edge_id
      string workflow_id
      string from_node
      string to_node
    }
```

This diagram is a logical proposal based on current domain concepts and future persistence needs. No migrations, database connection, or PostgreSQL instance exist. Table shape, retention, tenancy, immutability, and authorization require design before implementation.

## 9. Authentication and authorization flow

```mermaid
flowchart LR
    subgraph Current[Current local demo]
      Browser[Browser] -->|No sign-in or user token| API[Unauthenticated local API]
      API --> Fixture[One synthetic incident]
    end
    subgraph Future[Future hosted design, not implemented]
      User[Signed-in user] --> Identity[Identity provider]
      Identity -->|JWT| HostedAPI[API validates identity and access]
      HostedAPI --> Policy[Authorize each incident and decision]
      Policy --> Store[(Tenant-scoped persistence)]
    end
```

The current API has no authentication or per-user authorization and is intended for the local synthetic demo. The future flow is a design direction only; an identity provider and data store have not been selected or configured for deployment.

## 10. Human approval and recovery flow

```mermaid
flowchart TD
    Proposal[Fixed retry proposal shown as simulation] --> Human[Operator chooses approve or reject]
    Human -->|Decision and 5–500 character rationale| API[Approval endpoint validates input]
    API --> Record[Record actor label, decision, rationale, UTC time]
    Record --> History[Show in-memory approval history]
    History --> NoAction[Execution remains disabled]
    NoAction -. future only, separate design and owner approval .-> Gate[Reviewed authorization and execution plan]
```

The present flow records a simulated choice and has no executor. Any future recovery execution requires a separate reviewed plan and explicit project-owner authorization, with server-side checks and additional safety design.

## 11. Deployment architecture

```mermaid
flowchart LR
    subgraph LocalMachine[One developer machine]
      Browser[Browser]
      Vite[Vite development server :5173]
      API[Uvicorn and FastAPI :8000]
      Fixture[In-process synthetic fixture]
      Browser --> Vite
      Vite -->|HTTP API requests| API
      API --> Fixture
    end
    API -. optional user-triggered request .-> Gemini[Google Gemini API]
```

The supported setup runs the frontend and API locally. No container, hosted environment, database, or production deployment is configured. Gemini is contacted only if server-side configuration is supplied and the operator requests analysis.

## 12. GitHub CI/CD workflow

```mermaid
flowchart LR
    Commit[Local commit] --> Local[Developer can run documented checks]
    Local -->|After an authorized push or pull request| CI[GitHub Actions CI workflow]
    CI --> Backend[Backend pytest on Python 3.11 and 3.14]
    CI --> Frontend[Frontend tests and production build on Node 22.12]
    Backend --> Checks[Read-only checks; no release/deploy]
    Frontend --> Checks
    Local -. no remote configured .-> Pending[No GitHub-hosted run observed]
```

The workflow exists locally and runs only on GitHub events. The repository has no configured remote, so no GitHub-hosted run has occurred. The workflow does not publish or deploy.

## 13. Eight-stage Codex lifecycle

```mermaid
flowchart LR
    S1[01 Understand<br/>documented] --> S2[02 Plan<br/>documented]
    S2 --> S3[03 Build<br/>local slice]
    S3 --> S4[04 Test<br/>automated tests]
    S4 --> S5[05 Review<br/>review recorded]
    S5 --> S6[06 Document<br/>current stage]
    S6 -. pending owner approval .-> S7[07 Ship<br/>not started]
    S7 -. pending owner approval .-> S8[08 Automate<br/>not started]
```

Stages 01–05 have artifacts in this repository. Stage 06 adds this documentation and the current report. Stage 07 and Stage 08 are not started; arrows do not imply approval or completion.
