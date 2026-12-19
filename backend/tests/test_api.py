from batchflow_sentinel import api
from batchflow_sentinel.fixtures import INCIDENT_ID


def test_health_reports_local_demo_mode_and_ai_configuration(client, monkeypatch):
    monkeypatch.setattr(api, "ai_is_configured", lambda: False)

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "mode": "synthetic-demo-no-executor",
        "ai_available": False,
    }


def test_incident_list_and_detail_expose_synthetic_evidence(client):
    list_response = client.get("/api/incidents")
    detail_response = client.get(f"/api/incidents/{INCIDENT_ID}")

    assert list_response.status_code == 200
    assert len(list_response.json()["items"]) == 1
    assert list_response.json()["items"][0]["incident_id"] == INCIDENT_ID
    assert detail_response.status_code == 200
    detail = detail_response.json()
    assert detail["scenario_id"] == "northstar-settlement-missing-2026-12-16"
    assert detail["rules"][0]["status"] == "fail"
    assert detail["approvals"] == []


def test_unknown_incident_returns_404(client):
    response = client.get("/api/incidents/not-a-real-incident")

    assert response.status_code == 404


def test_local_frontend_origin_can_preflight_approval_post(client):
    response = client.options(
        f"/api/incidents/{INCIDENT_ID}/approval",
        headers={
            "Origin": "http://127.0.0.1:5173",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:5173"
    assert "POST" in response.headers["access-control-allow-methods"]


def test_approval_records_a_simulated_decision_without_execution(client):
    response = client.post(
        f"/api/incidents/{INCIDENT_ID}/approval",
        json={"decision": "approve", "rationale": "Approved for this demo review."},
    )

    assert response.status_code == 200
    approval = response.json()
    assert approval["decision"] == "approve"
    assert approval["actor"] == "Local demo operator"
    assert approval["execution_enabled"] is False
    assert "simulation only" in approval["proposal"]
    detail = client.get(f"/api/incidents/{INCIDENT_ID}").json()
    assert detail["approvals"] == [approval]


def test_approval_rejects_short_rationale(client):
    response = client.post(
        f"/api/incidents/{INCIDENT_ID}/approval",
        json={"decision": "reject", "rationale": "no"},
    )

    assert response.status_code == 422


def test_approval_rejects_whitespace_only_rationale(client):
    response = client.post(
        f"/api/incidents/{INCIDENT_ID}/approval",
        json={"decision": "reject", "rationale": "     "},
    )

    assert response.status_code == 422
    assert client.get(f"/api/incidents/{INCIDENT_ID}").json()["approvals"] == []


def test_approval_trims_rationale_before_recording(client):
    response = client.post(
        f"/api/incidents/{INCIDENT_ID}/approval",
        json={"decision": "reject", "rationale": "  Reviewed in demo.  "},
    )

    assert response.status_code == 200
    assert response.json()["rationale"] == "Reviewed in demo."


def test_investigation_returns_503_without_provider_configuration(client, monkeypatch):
    monkeypatch.setattr(api, "ai_is_configured", lambda: False)
    monkeypatch.setattr(api, "run_investigation", lambda: (_ for _ in ()).throw(AssertionError()))

    response = client.post(f"/api/incidents/{INCIDENT_ID}/investigate")

    assert response.status_code == 503
    assert response.json()["detail"] == "AI provider is not configured"


def test_investigation_is_user_triggered_and_returns_structured_result(client, monkeypatch):
    expected = {
        "mode": "openai-structured-output",
        "provider": "openai",
        "model": "synthetic-test-model",
        "summary": "Cause remains unknown.",
        "claims": [],
        "missing_information": ["Transfer acknowledgement"],
    }
    calls = []
    monkeypatch.setattr(api, "ai_is_configured", lambda: True)
    monkeypatch.setattr(api, "run_investigation", lambda: calls.append("called") or expected)

    response = client.post(f"/api/incidents/{INCIDENT_ID}/investigate")

    assert response.status_code == 200
    assert response.json() == expected
    assert calls == ["called"]


def test_provider_failure_does_not_leak_exception_details(client, monkeypatch):
    monkeypatch.setattr(api, "ai_is_configured", lambda: True)
    monkeypatch.setattr(
        api,
        "run_investigation",
        lambda: (_ for _ in ()).throw(RuntimeError("sensitive provider detail")),
    )

    response = client.post(f"/api/incidents/{INCIDENT_ID}/investigate")

    assert response.status_code == 502
    assert response.json()["detail"] == "AI investigation could not be completed"
    assert "sensitive provider detail" not in response.text
