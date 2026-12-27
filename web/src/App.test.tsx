import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import App from "./App";

const incidentId = "inc-20261216-001";
let aiAvailable = false;
let aiConnectionStatus: "unavailable" | "not_checked" | "connected" | "failed" = "unavailable";
let investigationFailure = false;
let approvalHistory: Record<string, unknown>[] = [];

const summary = {
  incident_id: incidentId,
  title: "Expected settlement file is overdue",
  status: "open",
  priority: "high",
  workflow_name: "Daily settlement intake",
  evaluated_at: "2026-12-16T03:15:00Z",
  summary: "The expected arrival deadline passed; cause unknown.",
};

function incidentDetail() {
  return {
    ...summary,
    organization: "Northstar Harbor Financial (fictional)",
    scenario_id: "northstar-settlement-missing-2026-12-16",
    workflow: {
      workflow_id: "wf-daily-settlement",
      name: "Daily settlement intake",
      business_context: "Synthetic inbound settlement processing",
    },
    expectation: {
      display_name: "Inbound settlement file",
      file_key: "settlement_20261216.csv",
      source_label: "Synthetic clearing partner",
      due_at: "2026-12-16T03:00:00Z",
    },
    evaluated_at: "2026-12-16T03:15:00Z",
    rules: [
      {
        rule_id: "file-arrival-deadline-v1",
        label: "Arrival deadline",
        status: "fail" as const,
        message: "The expected arrival deadline passed; cause unknown.",
        evidence_ids: ["ev-expectation-001"],
      },
    ],
    evidence: [
      {
        evidence_id: "ev-expectation-001",
        source: "synthetic-scheduler-config",
        event_type: "file.expected",
        occurred_at: "2026-12-15T18:00:00Z",
        attributes: { file_key: "settlement_20261216.csv" },
      },
      {
        evidence_id: "ev-job-waiting-001",
        source: "synthetic-batch-scheduler",
        event_type: "job.waiting_for_file",
        occurred_at: "2026-12-16T03:05:00Z",
        attributes: { waiting_for: "settlement_20261216.csv" },
      },
    ],
    dependencies: [
      { node_id: "step-receive", label: "Receive settlement file", state: "waiting" },
      { node_id: "step-validate", label: "Validate settlement records", state: "blocked" },
      { node_id: "step-post", label: "Post settlement batch", state: "blocked" },
    ],
    investigation: {
      mode: "deterministic-demo",
      facts: [
        {
          claim_type: "fact",
          text: "The validation job is waiting for this file.",
          evidence_ids: ["ev-job-waiting-001"],
        },
      ],
      hypotheses: [],
      unknowns: ["The reason the file has not arrived is not established."],
    },
    guidance: [
      { kind: "read-only-check", text: "Check transfer-system event history for this file key." },
    ],
    recovery: { execution_enabled: false, approval_required: true },
    approvals: approvalHistory,
  };
}

function jsonResponse(value: unknown, status = 200) {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => value,
  } as Response;
}

beforeEach(() => {
  window.localStorage.clear();
  aiAvailable = false;
  aiConnectionStatus = "unavailable";
  investigationFailure = false;
  approvalHistory = [];
  const fetchMock = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = String(input);
    const method = init?.method ?? "GET";

    if (url.endsWith("/api/health")) {
      return jsonResponse({ ai_available: aiAvailable, ai_configured: aiAvailable, ai_provider: "gemini", ai_connection_status: aiConnectionStatus });
    }
    if (url.endsWith("/api/incidents")) {
      return jsonResponse({ items: [summary] });
    }
    if (method === "POST" && url.endsWith("/investigate")) {
      if (investigationFailure) return jsonResponse({ detail: "AI investigation could not be completed" }, 502);
      return jsonResponse({
        mode: "gemini-structured-output",
        provider: "gemini",
        model: "synthetic-test-model",
        summary: "The validation job is waiting; the source-side cause remains unknown.",
        claims: [
          {
            claim_type: "fact",
            text: "The validation job is waiting for the expected file.",
            evidence_ids: ["ev-job-waiting-001"],
          },
        ],
        missing_information: ["Transfer acknowledgement"],
      });
    }
    if (method === "POST" && url.endsWith("/approval")) {
      const body = JSON.parse(String(init?.body)) as { decision: string; rationale: string };
      const approval = {
        approval_id: "approval-test-001",
        proposal: "Retry settlement validation job (simulation only)",
        decision: body.decision,
        actor: "Local demo operator",
        rationale: body.rationale,
        recorded_at: "2026-12-16T04:00:00Z",
        execution_enabled: false,
      };
      approvalHistory = [approval];
      return jsonResponse(approval);
    }
    if (url.endsWith(`/api/incidents/${incidentId}`)) {
      return jsonResponse(incidentDetail());
    }
    return jsonResponse({ detail: "Not found" }, 404);
  });
  vi.stubGlobal("fetch", fetchMock);
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe("incident desk", () => {
  it("shows the supplied incident facts and unknown cause when AI is not configured", async () => {
    render(<App />);

    expect(await screen.findByRole("heading", { name: summary.title })).toBeTruthy();
    expect(screen.getByText("Root cause not established")).toBeTruthy();
    expect(screen.getByText("The validation job is waiting for this file.")).toBeTruthy();
    expect(screen.getByRole("button", { name: "Gemini investigation unavailable" }).hasAttribute("disabled")).toBe(true);
    expect(screen.getAllByText("Gemini investigation unavailable")).toHaveLength(2);
  });

  it("only requests AI analysis after the operator selects the action", async () => {
    aiAvailable = true;
    aiConnectionStatus = "not_checked";
    const user = userEvent.setup();
    render(<App />);

    const action = await screen.findByRole("button", { name: /Generate Gemini analysis/ });
    expect(action).toBeTruthy();
    expect(vi.mocked(fetch).mock.calls.some(([, init]) => init?.method === "POST")).toBe(false);

    await user.click(action);

    expect(await screen.findByText(/The validation job is waiting; the source-side cause remains unknown/)).toBeTruthy();
    expect(await screen.findByText(/Evidence IDs checked/)).toBeTruthy();
    expect(await screen.findByText("Gemini connected")).toBeTruthy();
    expect(vi.mocked(fetch).mock.calls.some(([url, init]) => String(url).endsWith("/investigate") && init?.method === "POST")).toBe(true);
  });

  it("shows a failed connection state when an investigation request fails", async () => {
    aiAvailable = true;
    aiConnectionStatus = "not_checked";
    investigationFailure = true;
    const user = userEvent.setup();
    render(<App />);

    await user.click(await screen.findByRole("button", { name: /Generate Gemini analysis/ }));

    expect(await screen.findByText("Gemini connection failed")).toBeTruthy();
    expect((await screen.findByRole("alert")).textContent).toContain("AI investigation could not be completed");
  });

  it("requires a rationale and records approval as a non-executing simulation", async () => {
    const user = userEvent.setup();
    render(<App />);

    await user.click(await screen.findByRole("button", { name: /Review retry proposal/ }));
    const approve = screen.getByRole("button", { name: "Approve in demo" });
    expect(approve.hasAttribute("disabled")).toBe(true);
    await user.type(screen.getByLabelText("Decision rationale"), "Approved for synthetic review.");
    await user.click(approve);

    expect((await screen.findByRole("status")).textContent).toContain("No job was run.");
    expect(await screen.findByText(/Approved for synthetic review/)).toBeTruthy();
    expect(vi.mocked(fetch).mock.calls.some(([url, init]) => String(url).endsWith("/approval") && init?.method === "POST")).toBe(true);
  });

  it("derives dashboard counts from API data and persists the selected theme", async () => {
    const user = userEvent.setup();
    render(<App />);

    expect(await screen.findByText("At risk")).toBeTruthy();
    expect(screen.queryByText("BLOCKED STAGES")).toBeNull();
    const failedJobsMetric = screen.getByText("FAILED JOBS").closest(".metric-card")?.querySelector(".metric-value");
    expect(failedJobsMetric?.textContent).toBe("Not reported");
    expect(screen.getByText("2 blocked")).toBeTruthy();
    const themeButton = screen.getByRole("button", { name: "Switch to dark theme" });
    await user.click(themeButton);

    expect(screen.getByRole("button", { name: "Switch to light theme" }).getAttribute("aria-pressed")).toBe("true");
    expect(window.localStorage.getItem("batchflow-theme")).toBe("dark");
  });

  it("refreshes API data without reloading the page", async () => {
    const user = userEvent.setup();
    render(<App />);
    await screen.findByRole("heading", { name: summary.title });
    const healthCalls = vi.mocked(fetch).mock.calls.filter(([url]) => String(url).endsWith("/api/health")).length;

    const refreshButton = screen.getByRole("button", { name: /Refresh data/ });
    await user.click(refreshButton);

    expect(vi.mocked(fetch).mock.calls.filter(([url]) => String(url).endsWith("/api/health")).length).toBe(healthCalls + 1);
    expect(await screen.findByRole("heading", { name: summary.title })).toBeTruthy();
  });
});
