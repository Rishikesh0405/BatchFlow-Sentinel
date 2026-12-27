import { useEffect, useState } from "react";

type IncidentSummary = {
  incident_id: string;
  title: string;
  status: string;
  priority: string;
  workflow_name: string;
  evaluated_at: string;
  summary: string;
};

type Rule = {
  rule_id: string;
  label: string;
  status: "pass" | "fail" | "unknown";
  message: string;
  evidence_ids: string[];
};

type Evidence = {
  evidence_id: string;
  source: string;
  event_type: string;
  occurred_at: string;
  attributes: Record<string, unknown>;
};

type AIInvestigation = {
  mode: string;
  provider: string;
  model: string;
  summary: string;
  claims: { claim_type: string; text: string; evidence_ids: string[] }[];
  missing_information: string[];
};

type AIConnectionStatus = "unavailable" | "not_checked" | "connected" | "failed";

type Approval = {
  approval_id: string;
  proposal: string;
  decision: "approve" | "reject";
  actor: string;
  rationale: string;
  recorded_at: string;
  execution_enabled: false;
};

type IncidentDetail = IncidentSummary & {
  organization: string;
  scenario_id: string;
  workflow: { workflow_id: string; name: string; business_context: string };
  expectation: {
    display_name: string;
    file_key: string;
    source_label: string;
    due_at: string;
  };
  evaluated_at: string;
  rules: Rule[];
  evidence: Evidence[];
  dependencies: { node_id: string; label: string; state: string }[];
  investigation: {
    mode: string;
    facts: { claim_type: string; text: string; evidence_ids: string[] }[];
    hypotheses: string[];
    unknowns: string[];
  };
  guidance: { kind: string; text: string }[];
  recovery: { execution_enabled: boolean; approval_required: boolean };
  approvals: Approval[];
};

const API_BASE = (import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

function formatTime(value: string) {
  return new Intl.DateTimeFormat("en-IN", {
    dateStyle: "medium",
    timeStyle: "short",
    timeZone: "UTC",
  }).format(new Date(value)) + " UTC";
}

function StatusPill({ status }: { status: string }) {
  return <span className={`status-pill status-${status}`}>{status}</span>;
}

function App() {
  const [summary, setSummary] = useState<IncidentSummary | null>(null);
  const [incident, setIncident] = useState<IncidentDetail | null>(null);
  const [openIncidentCount, setOpenIncidentCount] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [theme, setTheme] = useState<"light" | "dark">(() =>
    window.localStorage.getItem("batchflow-theme") === "dark" ? "dark" : "light",
  );
  const [apiOnline, setApiOnline] = useState(false);
  const [aiConfigured, setAiConfigured] = useState(false);
  const [aiProvider, setAiProvider] = useState("gemini");
  const [aiConnectionStatus, setAiConnectionStatus] = useState<AIConnectionStatus>("unavailable");
  const [aiResult, setAiResult] = useState<AIInvestigation | null>(null);
  const [aiBusy, setAiBusy] = useState(false);
  const [aiError, setAiError] = useState<string | null>(null);
  const [approvalOpen, setApprovalOpen] = useState(false);
  const [approvalRationale, setApprovalRationale] = useState("");
  const [approvalBusy, setApprovalBusy] = useState(false);
  const [approvalMessage, setApprovalMessage] = useState<string | null>(null);
  const aiProviderLabel = aiProvider === "gemini" ? "Gemini" : "AI";

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    window.localStorage.setItem("batchflow-theme", theme);
  }, [theme]);

  async function refreshData() {
    setRefreshing(true);
    setError(null);
    try {
      const healthResponse = await fetch(`${API_BASE}/api/health`);
      if (healthResponse.ok) {
        const health = (await healthResponse.json()) as {
          ai_configured?: boolean;
          ai_available?: boolean;
          ai_provider?: string;
          ai_connection_status?: AIConnectionStatus;
        };
        const configured = Boolean(health.ai_configured ?? health.ai_available);
        setAiProvider(health.ai_provider || "gemini");
        setAiConfigured(configured);
        setAiConnectionStatus(configured ? health.ai_connection_status ?? "not_checked" : "unavailable");
      }
      const listResponse = await fetch(`${API_BASE}/api/incidents`);
      if (!listResponse.ok) throw new Error(`Incident service returned ${listResponse.status}`);
      const list = (await listResponse.json()) as { items: IncidentSummary[] };
      const selected = list.items[0];
      setOpenIncidentCount(list.items.filter((item) => item.status === "open").length);
      if (!selected) {
        setSummary(null);
        setIncident(null);
        setApiOnline(true);
        return;
      }
      const detailResponse = await fetch(`${API_BASE}/api/incidents/${selected.incident_id}`);
      if (!detailResponse.ok) throw new Error(`Incident detail returned ${detailResponse.status}`);
      const detail = (await detailResponse.json()) as IncidentDetail;
      setSummary(selected);
      setIncident(detail);
      setApiOnline(true);
    } catch (cause) {
      setApiOnline(false);
      setError(cause instanceof Error ? cause.message : "Unable to load incident data.");
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }

  useEffect(() => { void refreshData(); }, []);

  async function generateInvestigation() {
    if (!incident || !aiConfigured || aiBusy) return;
    let unavailableResponse = false;
    setAiBusy(true);
    setAiError(null);
    try {
      const response = await fetch(`${API_BASE}/api/incidents/${incident.incident_id}/investigate`, { method: "POST" });
      const body = await response.json();
      if (!response.ok) {
        unavailableResponse = response.status === 503;
        setAiConnectionStatus(unavailableResponse ? "unavailable" : "failed");
        throw new Error(body.detail || "AI investigation could not be completed.");
      }
      setAiResult(body as AIInvestigation);
      setAiConnectionStatus("connected");
    } catch (cause) {
      if (!unavailableResponse) setAiConnectionStatus("failed");
      setAiError(cause instanceof Error ? cause.message : "AI investigation could not be completed.");
    } finally {
      setAiBusy(false);
    }
  }

  async function submitApproval(decision: "approve" | "reject") {
    if (!incident || approvalBusy) return;
    setApprovalBusy(true);
    setApprovalMessage(null);
    try {
      const response = await fetch(`${API_BASE}/api/incidents/${incident.incident_id}/approval`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ decision, rationale: approvalRationale }),
      });
      const body = await response.json();
      if (!response.ok) throw new Error(body.detail || "Approval could not be recorded.");
      const updated = await fetch(`${API_BASE}/api/incidents/${incident.incident_id}`);
      if (updated.ok) setIncident((await updated.json()) as IncidentDetail);
      setApprovalMessage(`Demo decision recorded: ${decision}. No job was run.`);
      setApprovalOpen(false);
      setApprovalRationale("");
    } catch (cause) {
      setApprovalMessage(cause instanceof Error ? cause.message : "Approval could not be recorded.");
    } finally {
      setApprovalBusy(false);
    }
  }

  const evidenceById = new Map((incident?.evidence ?? []).map((item) => [item.evidence_id, item]));
  const blockedStages = incident?.dependencies.filter((step) => step.state === "blocked").length ?? 0;
  const evidenceSourceCount = new Set((incident?.evidence ?? []).map((item) => item.source)).size;
  const hasFailedRule = incident?.rules.some((rule) => rule.status === "fail") ?? false;
  const hasUnknownRule = incident?.rules.some((rule) => rule.status === "unknown") ?? false;
  const pipelineHealth = !incident ? "No data" : hasFailedRule ? "At risk" : hasUnknownRule ? "Unknown" : incident.rules.length > 0 ? "Healthy" : "No data";
  const todayLabel = new Intl.DateTimeFormat("en-US", { weekday: "long", month: "long", day: "numeric", year: "numeric" }).format(new Date()).toUpperCase();

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand-lockup">
          <div className="brand-mark" aria-hidden="true"><span /><span /><span /></div>
          <div><strong>BatchFlow</strong><small>SENTINEL</small></div>
        </div>
        <div className="workspace-label">WORKSPACE</div>
        <button className="nav-item active" onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })}><span className="nav-icon">◈</span><span className="nav-label">Incident desk</span><span className="nav-count">{openIncidentCount}</span></button>
        <button className="nav-item" onClick={() => document.getElementById("pipeline-monitoring")?.scrollIntoView({ behavior: "smooth", block: "center" })}><span className="nav-icon">⌘</span><span className="nav-label">Pipelines</span></button>
        <button className="nav-item" onClick={() => document.getElementById("evidence-library")?.scrollIntoView({ behavior: "smooth", block: "center" })}><span className="nav-icon">▤</span><span className="nav-label">Evidence library</span></button>
        <div className="sidebar-bottom">
          <div className="demo-card"><span className="demo-dot" /> Synthetic demo data</div>
          <div className="user-chip"><div className="avatar">OP</div><div><strong>Operations</strong><small>Local demo</small></div><span className="more">···</span></div>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="breadcrumbs"><span>Operations</span><b>/</b><strong>Incident desk</strong></div>
          <div className="top-actions"><span className={`connection ${apiOnline ? "online" : "offline"}`}><i /> {apiOnline ? "API connected" : "API unavailable"}</span><span className={`connection ai-connection ai-${aiConnectionStatus}`} title={aiConfigured ? `${aiProviderLabel} configured in the backend environment` : "Set GEMINI_API_KEY and GEMINI_MODEL in the backend environment"}><i /> {aiConnectionStatus === "unavailable" ? `${aiProviderLabel} investigation unavailable` : aiConnectionStatus === "not_checked" ? `${aiProviderLabel} configured · not checked` : aiConnectionStatus === "connected" ? `${aiProviderLabel} connected` : `${aiProviderLabel} connection failed`}</span><button className="theme-toggle" onClick={() => setTheme((current) => current === "light" ? "dark" : "light")} aria-label={`Switch to ${theme === "light" ? "dark" : "light"} theme`} aria-pressed={theme === "dark"}>{theme === "light" ? "Dark theme" : "Light theme"}</button></div>
        </header>

        <section className="page-content">
          <div className="page-heading">
            <div>
              <div className="eyebrow">{todayLabel} <span className="eyebrow-dot" /> DAILY OPERATIONS</div>
              <h1>Incident desk</h1>
              <p className="page-subtitle">See what failed, trace the evidence, and understand what needs attention.</p>
            </div>
            <button className="refresh-button" onClick={() => void refreshData()} disabled={refreshing}><span>↻</span> {refreshing ? "Refreshing…" : "Refresh data"}</button>
          </div>

          {error && <div className="error-banner" role="alert">Could not load the local API: {error}. Start the API using the README instructions.</div>}

          <div className="metric-grid">
            <article className={`metric-card ${openIncidentCount > 0 ? "metric-warning" : "metric-healthy"}`}><div className="metric-label">OPEN INCIDENTS <span className="metric-icon amber">!</span></div><div className="metric-value">{loading ? "—" : openIncidentCount}</div><div className="metric-note">From the incident API</div></article>
            <article className={`metric-card ${hasFailedRule ? "metric-warning" : pipelineHealth === "Healthy" ? "metric-healthy" : ""}`}><div className="metric-label">PIPELINE HEALTH <span className={`metric-icon ${hasFailedRule ? "amber" : pipelineHealth === "Healthy" ? "green" : "slate"}`}>●</span></div><div className="metric-value compact">{loading ? "Loading" : pipelineHealth}</div><div className="metric-note">Derived from incident rule results</div></article>
            <article className="metric-card metric-unavailable"><div className="metric-label">FAILED JOBS <span className="metric-icon slate">—</span></div><div className="metric-value compact">{loading ? "Loading" : "Not reported"}</div><div className="metric-note">The current API has no failed-job feed</div></article>
            <article className="metric-card"><div className="metric-label">EVIDENCE SOURCES <span className="metric-icon green">◉</span></div><div className="metric-value">{loading ? "—" : evidenceSourceCount}</div><div className="metric-note">Distinct sources in supplied events</div></article>
          </div>

          <div className="section-heading"><div><h2>Needs attention <span className="section-count">{String(openIncidentCount).padStart(2, "0")}</span></h2><p>Incidents detected from configured expectations and supplied events.</p></div><span className="result-count">{loading ? "Loading incidents…" : `${summary ? 1 : 0} incident shown`}</span></div>

          <div className="incident-layout">
            <section className="incident-list" aria-label="Incident list">
              <div className="list-toolbar"><span>INCIDENT</span><span>WORKFLOW</span><span>STATUS</span><span>UPDATED</span></div>
              {summary ? <button className="incident-row selected" onClick={() => document.getElementById("incident-detail")?.scrollIntoView({ behavior: "smooth", block: "start" })}>
                <div className="incident-title-cell"><span className="severity-mark" /><div><strong>{summary.title}</strong><small>{summary.incident_id} · {incident?.expectation.file_key}</small></div></div>
                <div className="workflow-cell">{summary.workflow_name}</div>
                <div><StatusPill status={summary.status} /></div>
                <div className="updated-cell">{formatTime(summary.evaluated_at)}</div>
              </button> : <div className="loading-row">{loading ? "Loading incident evidence…" : "No incidents are currently returned by the API."}</div>}
              <div className="list-footer"><span>Showing {summary ? "1" : "0"} of {summary ? "1" : "0"} incidents</span></div>
            </section>

            {incident && <section className="detail-panel" id="incident-detail">
              <div className="detail-header"><div><div className="detail-kicker"><span className="severity-tag">{incident.priority.toUpperCase()} PRIORITY</span><span className="detail-id">{incident.incident_id}</span></div><h2>{incident.title}</h2><p>{incident.workflow.name} <span>·</span> Updated {formatTime(incident.evaluated_at)}</p></div></div>

              <div className="summary-banner"><span className="summary-alert">!</span><div><strong>Arrival deadline missed</strong><p>{incident.summary}</p></div><span className="rule-badge">RULE DETECTED</span></div>

              <div className="detail-columns">
                <div className="detail-main-column">
                  <div className="panel-section"><div className="panel-title"><h3>Investigation summary</h3><div className="investigation-actions"><span className="deterministic-label"><i /> DETERMINISTIC</span><button className="ai-button" disabled={!aiConfigured || aiBusy} onClick={() => void generateInvestigation()}>{aiBusy ? "Investigating…" : aiConfigured ? `✳ Generate ${aiProviderLabel} analysis` : `${aiProviderLabel} investigation unavailable`}</button></div></div>
                    <p className="summary-copy">The expected <strong>{incident.expectation.file_key}</strong> from {incident.expectation.source_label} was due at {formatTime(incident.expectation.due_at)}. The evidence set includes a waiting validation job, but no matching file-arrival event.</p>
                    <div className="certainty-box"><span className="certainty-icon">?</span><div><strong>Root cause not established</strong><p>The available evidence confirms the missed expectation and waiting job. It does not show why delivery is late.</p></div></div>
                    {aiError && <div className="action-error" role="alert">{aiError}</div>}
                    {aiResult && <div className="ai-result"><div className="ai-result-heading"><strong>AI analysis · {aiResult.provider} / {aiResult.model}</strong><span>Evidence IDs checked</span></div><p>{aiResult.summary}</p>{aiResult.claims.map((claim, index) => <div className="ai-claim" key={`${claim.claim_type}-${index}`}><span>{claim.claim_type}</span><p>{claim.text}</p>{claim.evidence_ids.length > 0 && <small>Evidence: {claim.evidence_ids.join(", ")}</small>}</div>)}{aiResult.missing_information.length > 0 && <div className="ai-missing"><strong>Still unknown</strong><p>{aiResult.missing_information.join(" ")}</p></div>}</div>}
                  </div>

                  <div className="panel-section evidence-section"><div className="panel-title"><h3>Evidence timeline</h3><span className="text-button">{incident.evidence.length} events</span></div>
                    <div className="timeline">
                      {incident.evidence.map((item) => <article className="timeline-item" key={item.evidence_id}>
                        <span className={`timeline-marker ${item.event_type === "job.waiting_for_file" ? "marker-amber" : "marker-blue"}`} />
                        <div className="timeline-content"><div className="timeline-head"><strong>{item.event_type === "file.expected" ? "File arrival expected" : "Validation job waiting"}</strong><time>{formatTime(item.occurred_at)}</time></div><p>{item.event_type === "file.expected" ? `Expected from ${incident.expectation.source_label}` : `Waiting for ${String(item.attributes.waiting_for ?? incident.expectation.file_key)}`}</p><button className="evidence-link" onClick={() => document.getElementById(`library-${item.evidence_id}`)?.scrollIntoView({ behavior: "smooth", block: "center" })}><span>↳</span> {item.evidence_id} <span className="source-label">{item.source}</span></button></div>
                      </article>)}
                      <article className="timeline-item pending-item"><span className="timeline-marker marker-hollow" /><div className="timeline-content"><div className="timeline-head"><strong>No arrival event in evidence</strong><time>As of {formatTime(incident.evaluated_at)}</time></div><p>This describes the supplied evidence set; it does not identify the source-side cause.</p></div></article>
                    </div>
                  </div>

                  <div className="panel-section"><div className="panel-title"><h3>Rule checks</h3><span className="text-muted">Versioned, reproducible checks</span></div><div className="rule-list">{incident.rules.map((rule) => <div className="rule-row" key={rule.rule_id}><span className={`rule-status rule-${rule.status}`}>{rule.status === "pass" ? "✓" : rule.status === "fail" ? "!" : "·"}</span><div><strong>{rule.label}</strong><p>{rule.message}</p></div><span className="rule-version">v1</span></div>)}</div></div>
                </div>

                <aside className="detail-side-column">
                  <div className="side-card"><div className="panel-title"><h3>File expectation</h3><span className="tiny-icon">⌑</span></div><div className="file-name"><span className="file-icon">▤</span><div><strong>{incident.expectation.file_key}</strong><small>Inbound · CSV</small></div></div><dl className="metadata"><div><dt>Expected from</dt><dd>{incident.expectation.source_label}</dd></div><div><dt>Deadline</dt><dd>{formatTime(incident.expectation.due_at)}</dd></div><div><dt>Expected file ID</dt><dd>{incident.expectation.display_name}</dd></div></dl></div>

                  <div className="side-card" id="pipeline-monitoring"><div className="panel-title"><h3>Pipeline stages</h3><span className="impact-count">{blockedStages} blocked</span></div><div className="dependency-list">{incident.dependencies.map((step, index) => <div className="dependency-row" key={step.node_id}><span className={`dependency-node ${step.state}`} />{index < incident.dependencies.length - 1 && <span className="dependency-line" />}<div><strong>{step.label}</strong><small>{step.state === "waiting" ? "Waiting on file" : step.state === "blocked" ? "Blocked by previous step" : step.state}</small></div></div>)}</div><p className="impact-footnote">Configured workflow dependency. Business impact beyond this workflow is not supplied.</p></div>

                  <div className="side-card guidance-card"><div className="panel-title"><h3>Safe next checks</h3><span className="shield-icon">◇</span></div>{incident.guidance.map((item, index) => <div className="guidance-item" key={index}><span>{index + 1}</span><p>{item.text}</p></div>)}<div className="no-action-note"><span>⌁</span> Approval is recorded as a simulation; nothing executes.</div><button className="review-button" onClick={() => { setApprovalOpen((open) => !open); setApprovalMessage(null); }}>Review retry proposal <span>↗</span></button>{approvalOpen && <div className="approval-form"><strong>Retry settlement validation job</strong><p>Simulation only. This decision will not run or change a job.</p><label htmlFor="approval-rationale">Decision rationale</label><textarea id="approval-rationale" value={approvalRationale} onChange={(event) => setApprovalRationale(event.target.value)} minLength={5} maxLength={500} placeholder="Add a brief reason (5–500 characters)" /><div className="approval-actions"><button disabled={approvalBusy || approvalRationale.trim().length < 5} onClick={() => void submitApproval("reject")}>Reject</button><button disabled={approvalBusy || approvalRationale.trim().length < 5} onClick={() => void submitApproval("approve")}>Approve in demo</button></div></div>}{approvalMessage && <p className="approval-message" role="status">{approvalMessage}</p>}</div>
                </aside>
              </div>

              <div className="evidence-registry" id="evidence-library"><div className="registry-heading"><div><h3>Evidence library</h3><p>Supplied file and job events, linked to confirmed claims.</p></div><span className="synthetic-tag">SYNTHETIC</span></div>{incident.evidence.map((item) => <div className="registry-row" key={item.evidence_id}><span className="fact-tag">EVENT</span><p>{item.event_type}</p><div><code id={`library-${item.evidence_id}`}>{item.evidence_id} · {item.source} · {formatTime(item.occurred_at)}</code></div></div>)}{incident.investigation.facts.map((fact) => <div className="registry-row" key={fact.evidence_ids.join(":")}><span className="fact-tag">FACT</span><p>{fact.text}</p><div>{fact.evidence_ids.map((id) => <code key={id}>{id}{evidenceById.has(id) ? ` · ${evidenceById.get(id)?.source}` : " · expectation contract"}</code>)}</div></div>)}<div className="registry-row unknown-row"><span className="unknown-tag">UNKNOWN</span><p>{incident.investigation.unknowns.join(" ")}</p><div><code>No source-side cause is present in this evidence set</code></div></div>{incident.approvals.map((approval) => <div className="registry-row approval-history" key={approval.approval_id}><span className={approval.decision === "approve" ? "fact-tag" : "unknown-tag"}>{approval.decision.toUpperCase()}</span><p>{approval.proposal} · {approval.rationale}</p><div><code>{approval.actor} · {formatTime(approval.recorded_at)} · simulation only</code></div></div>)}</div>

              <div className="audit-footer"><span><i /> NO RECOVERY EXECUTOR</span><span>Scenario {incident.scenario_id}</span><span>Evaluated {formatTime(incident.evaluated_at)}</span></div>
            </section>}
          </div>
          <footer className="page-footer"><span>BatchFlow Sentinel <b>·</b> Synthetic operations demo</span><span>Every file has a journey. Every failure has an explanation.</span></footer>
        </section>
      </main>
    </div>
  );
}

export default App;
