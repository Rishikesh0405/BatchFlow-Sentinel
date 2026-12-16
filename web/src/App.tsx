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
  const [error, setError] = useState<string | null>(null);
  const [apiOnline, setApiOnline] = useState(false);
  const [aiEnabled, setAiEnabled] = useState(false);
  const [aiResult, setAiResult] = useState<AIInvestigation | null>(null);
  const [aiBusy, setAiBusy] = useState(false);
  const [aiError, setAiError] = useState<string | null>(null);
  const [approvalOpen, setApprovalOpen] = useState(false);
  const [approvalRationale, setApprovalRationale] = useState("");
  const [approvalBusy, setApprovalBusy] = useState(false);
  const [approvalMessage, setApprovalMessage] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    async function load() {
      try {
        const healthResponse = await fetch(`${API_BASE}/api/health`);
        if (healthResponse.ok) {
          const health = (await healthResponse.json()) as { ai_available?: boolean };
          if (active) setAiEnabled(Boolean(health.ai_available));
        }
        const listResponse = await fetch(`${API_BASE}/api/incidents`);
        if (!listResponse.ok) throw new Error(`Incident service returned ${listResponse.status}`);
        const list = (await listResponse.json()) as { items: IncidentSummary[] };
        const selected = list.items[0];
        if (!selected) throw new Error("No synthetic incident is available.");
        const detailResponse = await fetch(`${API_BASE}/api/incidents/${selected.incident_id}`);
        if (!detailResponse.ok) throw new Error(`Incident detail returned ${detailResponse.status}`);
        const detail = (await detailResponse.json()) as IncidentDetail;
        if (active) {
          setSummary(selected);
          setIncident(detail);
          setApiOnline(true);
        }
      } catch (cause) {
        if (active) {
          setApiOnline(false);
          setError(cause instanceof Error ? cause.message : "Unable to load incident data.");
        }
      }
    }
    void load();
    return () => { active = false; };
  }, []);

  async function generateInvestigation() {
    if (!incident || !aiEnabled || aiBusy) return;
    setAiBusy(true);
    setAiError(null);
    try {
      const response = await fetch(`${API_BASE}/api/incidents/${incident.incident_id}/investigate`, { method: "POST" });
      const body = await response.json();
      if (!response.ok) throw new Error(body.detail || "AI investigation could not be completed.");
      setAiResult(body as AIInvestigation);
    } catch (cause) {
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

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand-lockup">
          <div className="brand-mark" aria-hidden="true"><span /><span /><span /></div>
          <div><strong>BatchFlow</strong><small>SENTINEL</small></div>
        </div>
        <div className="workspace-label">WORKSPACE</div>
        <button className="nav-item active"><span className="nav-icon">◈</span> Incident desk <span className="nav-count">1</span></button>
        <button className="nav-item muted" disabled><span className="nav-icon">⌘</span> Pipelines <span className="soon">SOON</span></button>
        <button className="nav-item muted" disabled><span className="nav-icon">▤</span> Evidence library <span className="soon">SOON</span></button>
        <div className="sidebar-bottom">
          <div className="demo-card"><span className="demo-dot" /> Synthetic demo data</div>
          <div className="user-chip"><div className="avatar">OP</div><div><strong>Operations</strong><small>Local demo</small></div><span className="more">···</span></div>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="breadcrumbs"><span>Operations</span><b>/</b><strong>Incident desk</strong></div>
          <div className="top-actions"><span className={`connection ${apiOnline ? "online" : "offline"}`}><i /> {apiOnline ? "API connected" : "API unavailable"}</span><button className="help-button" aria-label="Help">?</button></div>
        </header>

        <section className="page-content">
          <div className="page-heading">
            <div>
              <div className="eyebrow">WEDNESDAY, DECEMBER 16, 2026 <span className="eyebrow-dot" /> DAILY OPERATIONS</div>
              <h1>Incident desk</h1>
              <p className="page-subtitle">See what failed, trace the evidence, and understand what needs attention.</p>
            </div>
            <button className="refresh-button" onClick={() => window.location.reload()}><span>↻</span> Refresh data</button>
          </div>

          {error && <div className="error-banner" role="alert">Could not load the local API: {error}. Start the API using the README instructions.</div>}

          <div className="metric-grid">
            <article className="metric-card"><div className="metric-label">OPEN INCIDENTS <span className="metric-icon amber">!</span></div><div className="metric-value">{incident ? "01" : "—"}</div><div className="metric-note">Needs investigation</div></article>
            <article className="metric-card"><div className="metric-label">WORKFLOW STEPS <span className="metric-icon blue">↗</span></div><div className="metric-value">03</div><div className="metric-note">In the configured dependency chain</div></article>
            <article className="metric-card"><div className="metric-label">EVIDENCE SOURCES <span className="metric-icon green">◉</span></div><div className="metric-value">02</div><div className="metric-note">Scheduler config · batch scheduler</div></article>
            <article className="metric-card"><div className="metric-label">AI INVESTIGATION <span className="metric-icon slate">✳</span></div><div className="metric-value compact">{aiEnabled ? "Available on request" : "Not connected"}</div><div className="metric-note">{aiEnabled ? "One provider · synthetic evidence only" : "Current summary uses deterministic rules"}</div></article>
          </div>

          <div className="section-heading"><div><h2>Needs attention <span className="section-count">01</span></h2><p>Incidents detected from configured expectations and supplied events.</p></div><button className="filter-button">All incidents <span>⌄</span></button></div>

          <div className="incident-layout">
            <section className="incident-list" aria-label="Incident list">
              <div className="list-toolbar"><span>INCIDENT</span><span>WORKFLOW</span><span>STATUS</span><span>UPDATED</span></div>
              {summary ? <button className="incident-row selected" onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })}>
                <div className="incident-title-cell"><span className="severity-mark" /><div><strong>{summary.title}</strong><small>{summary.incident_id} · {incident?.expectation.file_key}</small></div></div>
                <div className="workflow-cell">{summary.workflow_name}</div>
                <div><StatusPill status={summary.status} /></div>
                <div className="updated-cell">{formatTime(summary.evaluated_at)}</div>
              </button> : <div className="loading-row">Loading incident evidence…</div>}
              <div className="list-footer"><span>Showing {summary ? "1" : "0"} of {summary ? "1" : "0"} incidents</span><span className="page-controls">‹ <b>1</b> ›</span></div>
            </section>

            {incident && <section className="detail-panel">
              <div className="detail-header"><div><div className="detail-kicker"><span className="severity-tag">HIGH PRIORITY</span><span className="detail-id">{incident.incident_id}</span></div><h2>{incident.title}</h2><p>{incident.workflow.name} <span>·</span> Updated {formatTime(incident.evaluated_at)}</p></div><button className="more-button" aria-label="More incident actions">···</button></div>

              <div className="summary-banner"><span className="summary-alert">!</span><div><strong>Arrival deadline missed</strong><p>{incident.summary}</p></div><span className="rule-badge">RULE DETECTED</span></div>

              <div className="detail-columns">
                <div className="detail-main-column">
                  <div className="panel-section"><div className="panel-title"><h3>Investigation summary</h3><div className="investigation-actions"><span className="deterministic-label"><i /> DETERMINISTIC</span><button className="ai-button" disabled={!aiEnabled || aiBusy} onClick={() => void generateInvestigation()}>{aiBusy ? "Investigating…" : aiEnabled ? "✳ Generate AI analysis" : "AI not configured"}</button></div></div>
                    <p className="summary-copy">The expected <strong>{incident.expectation.file_key}</strong> from {incident.expectation.source_label} was due at {formatTime(incident.expectation.due_at)}. The evidence set includes a waiting validation job, but no matching file-arrival event.</p>
                    <div className="certainty-box"><span className="certainty-icon">?</span><div><strong>Root cause not established</strong><p>The available evidence confirms the missed expectation and waiting job. It does not show why delivery is late.</p></div></div>
                    {aiError && <div className="action-error" role="alert">{aiError}</div>}
                    {aiResult && <div className="ai-result"><div className="ai-result-heading"><strong>AI analysis · {aiResult.provider} / {aiResult.model}</strong><span>Evidence references validated</span></div><p>{aiResult.summary}</p>{aiResult.claims.map((claim, index) => <div className="ai-claim" key={`${claim.claim_type}-${index}`}><span>{claim.claim_type}</span><p>{claim.text}</p>{claim.evidence_ids.length > 0 && <small>Evidence: {claim.evidence_ids.join(", ")}</small>}</div>)}{aiResult.missing_information.length > 0 && <div className="ai-missing"><strong>Still unknown</strong><p>{aiResult.missing_information.join(" ")}</p></div>}</div>}
                  </div>

                  <div className="panel-section evidence-section"><div className="panel-title"><h3>Evidence timeline</h3><button className="text-button">{incident.evidence.length} events <span>⌄</span></button></div>
                    <div className="timeline">
                      {incident.evidence.map((item) => <article className="timeline-item" key={item.evidence_id}>
                        <span className={`timeline-marker ${item.event_type === "job.waiting_for_file" ? "marker-amber" : "marker-blue"}`} />
                        <div className="timeline-content"><div className="timeline-head"><strong>{item.event_type === "file.expected" ? "File arrival expected" : "Validation job waiting"}</strong><time>{formatTime(item.occurred_at)}</time></div><p>{item.event_type === "file.expected" ? `Expected from ${incident.expectation.source_label}` : `Waiting for ${String(item.attributes.waiting_for ?? incident.expectation.file_key)}`}</p><button className="evidence-link" onClick={() => document.getElementById(item.evidence_id)?.scrollIntoView({ behavior: "smooth", block: "center" })}><span>↳</span> {item.evidence_id} <span className="source-label">{item.source}</span></button></div>
                      </article>)}
                      <article className="timeline-item pending-item"><span className="timeline-marker marker-hollow" /><div className="timeline-content"><div className="timeline-head"><strong>No arrival event in evidence</strong><time>As of {formatTime(incident.evaluated_at)}</time></div><p>This describes the supplied evidence set; it does not identify the source-side cause.</p></div></article>
                    </div>
                  </div>

                  <div className="panel-section"><div className="panel-title"><h3>Rule checks</h3><span className="text-muted">Versioned, reproducible checks</span></div><div className="rule-list">{incident.rules.map((rule) => <div className="rule-row" key={rule.rule_id}><span className={`rule-status rule-${rule.status}`}>{rule.status === "pass" ? "✓" : rule.status === "fail" ? "!" : "·"}</span><div><strong>{rule.label}</strong><p>{rule.message}</p></div><span className="rule-version">v1</span></div>)}</div></div>
                </div>

                <aside className="detail-side-column">
                  <div className="side-card"><div className="panel-title"><h3>File expectation</h3><span className="tiny-icon">⌑</span></div><div className="file-name"><span className="file-icon">▤</span><div><strong>{incident.expectation.file_key}</strong><small>Inbound · CSV</small></div></div><dl className="metadata"><div><dt>Expected from</dt><dd>{incident.expectation.source_label}</dd></div><div><dt>Deadline</dt><dd>{formatTime(incident.expectation.due_at)}</dd></div><div><dt>Expected file ID</dt><dd>{incident.expectation.display_name}</dd></div></dl></div>

                  <div className="side-card"><div className="panel-title"><h3>Downstream impact</h3><span className="impact-count">2 blocked</span></div><div className="dependency-list">{incident.dependencies.map((step, index) => <div className="dependency-row" key={step.node_id}><span className={`dependency-node ${step.state}`} />{index < incident.dependencies.length - 1 && <span className="dependency-line" />}<div><strong>{step.label}</strong><small>{step.state === "waiting" ? "Waiting on file" : "Blocked by previous step"}</small></div></div>)}</div><p className="impact-footnote">Configured workflow dependency. Business impact beyond this workflow is not supplied.</p></div>

                  <div className="side-card guidance-card"><div className="panel-title"><h3>Safe next checks</h3><span className="shield-icon">◇</span></div>{incident.guidance.map((item, index) => <div className="guidance-item" key={index}><span>{index + 1}</span><p>{item.text}</p></div>)}<div className="no-action-note"><span>⌁</span> Approval is recorded as a simulation; nothing executes.</div><button className="review-button" onClick={() => { setApprovalOpen((open) => !open); setApprovalMessage(null); }}>Review retry proposal <span>↗</span></button>{approvalOpen && <div className="approval-form"><strong>Retry settlement validation job</strong><p>Simulation only. This decision will not run or change a job.</p><label htmlFor="approval-rationale">Decision rationale</label><textarea id="approval-rationale" value={approvalRationale} onChange={(event) => setApprovalRationale(event.target.value)} minLength={5} maxLength={500} placeholder="Add a brief reason (5–500 characters)" /><div className="approval-actions"><button disabled={approvalBusy || approvalRationale.trim().length < 5} onClick={() => void submitApproval("reject")}>Reject</button><button disabled={approvalBusy || approvalRationale.trim().length < 5} onClick={() => void submitApproval("approve")}>Approve in demo</button></div></div>}{approvalMessage && <p className="approval-message" role="status">{approvalMessage}</p>}</div>
                </aside>
              </div>

              <div className="evidence-registry"><div className="registry-heading"><div><h3>Source evidence</h3><p>Each confirmed statement links to a supplied synthetic event.</p></div><span className="synthetic-tag">SYNTHETIC</span></div>{incident.investigation.facts.map((fact) => <div className="registry-row" key={fact.evidence_ids.join(":")}><span className="fact-tag">FACT</span><p>{fact.text}</p><div>{fact.evidence_ids.map((id) => <code id={id} key={id}>{id}{evidenceById.has(id) ? ` · ${evidenceById.get(id)?.source}` : " · expectation contract"}</code>)}</div></div>)}<div className="registry-row unknown-row"><span className="unknown-tag">UNKNOWN</span><p>{incident.investigation.unknowns.join(" ")}</p><div><code>No source-side cause is present in this evidence set</code></div></div>{incident.approvals.map((approval) => <div className="registry-row approval-history" key={approval.approval_id}><span className={approval.decision === "approve" ? "fact-tag" : "unknown-tag"}>{approval.decision.toUpperCase()}</span><p>{approval.proposal} · {approval.rationale}</p><div><code>{approval.actor} · {formatTime(approval.recorded_at)} · simulation only</code></div></div>)}</div>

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
