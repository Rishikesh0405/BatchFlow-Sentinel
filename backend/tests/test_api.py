import pytest

from batchflow_sentinel import api
from batchflow_sentinel.fixtures import INCIDENT_ID
from batchflow_sentinel.investigation import gemini_timeout_seconds


def test_local_environment_loader_reads_backend_env_and_keeps_process_precedence(tmp_path, monkeypatch):
    backend_dir = tmp_path / "backend"
    backend_dir.mkdir()
    (tmp_path / ".env").write_text("GEMINI_MODEL=root-model\n", encoding="utf-8")
    (backend_dir / ".env").write_text(
        "AI_PROVIDER=gemini\nGEMINI_API_KEY=test-key-from-file\nGEMINI_MODEL=backend-model\nGEMINI_TIMEOUT_SECONDS=45\nGEMINI_MAX_RETRIES=1\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("GEMINI_MODEL", "process-model")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_TIMEOUT_SECONDS", raising=False)
    monkeypatch.delenv("GEMINI_MAX_RETRIES", raising=False)

    api.load_local_environment(tmp_path)

    assert api.ai_configuration() == ("gemini", "test-key-from-file", "process-model")
    assert gemini_timeout_seconds() == 45
    assert api.os.getenv("GEMINI_MAX_RETRIES") == "1"


def test_health_reports_local_demo_mode_and_ai_configuration(client, monkeypatch):
    monkeypatch.setattr(api, "ai_is_configured", lambda: False)
    monkeypatch.setattr(api, "ai_configuration", lambda: ("gemini", None, None))

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "mode": "synthetic-demo-no-executor",
        "ai_available": False,
        "ai_configured": False,
        "ai_provider": "gemini",
        "ai_connection_status": "unavailable",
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


def test_complete_missing_file_to_simulated_approval_workflow(client):
    """Exercise the deterministic API flow without substituting fixture data."""
    health_response = client.get("/api/health")
    list_response = client.get("/api/incidents")

    assert health_response.status_code == 200
    assert health_response.json()["mode"] == "synthetic-demo-no-executor"
    assert list_response.status_code == 200
    incident_id = list_response.json()["items"][0]["incident_id"]

    detail_response = client.get(f"/api/incidents/{incident_id}")
    assert detail_response.status_code == 200
    detail = detail_response.json()
    assert detail["status"] == "open"
    assert detail["expectation"]["file_key"] == "settlement_20261216.csv"
    assert detail["rules"][0]["status"] == "fail"
    assert detail["rules"][0]["evidence_ids"] == ["ev-expectation-001"]
    assert detail["rules"][1]["status"] == "unknown"
    assert detail["rules"][2]["status"] == "unknown"
    assert detail["investigation"]["mode"] == "deterministic-demo"
    assert detail["recovery"]["execution_enabled"] is False

    approval_response = client.post(
        f"/api/incidents/{incident_id}/approval",
        json={"decision": "approve", "rationale": "Approved for synthetic demonstration."},
    )
    assert approval_response.status_code == 200
    approval = approval_response.json()
    assert approval["decision"] == "approve"
    assert approval["execution_enabled"] is False
    assert client.get(f"/api/incidents/{incident_id}").json()["approvals"] == [approval]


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
        "mode": "gemini-structured-output",
        "provider": "gemini",
        "model": "synthetic-test-model",
        "summary": "Cause remains unknown.",
        "claims": [],
        "missing_information": ["Transfer acknowledgement"],
    }
    calls = []
    monkeypatch.setattr(api, "_ai_connection_status", "not_checked")
    monkeypatch.setattr(api, "ai_is_configured", lambda: True)
    monkeypatch.setattr(api, "ai_configuration", lambda: ("gemini", "test-key", "gemini-test-model"))
    monkeypatch.setattr(api, "run_investigation", lambda: calls.append("called") or expected)

    response = client.post(f"/api/incidents/{INCIDENT_ID}/investigate")

    assert response.status_code == 200
    assert response.json() == expected
    assert calls == ["called"]
    assert client.get("/api/health").json()["ai_connection_status"] == "connected"


@pytest.mark.parametrize(
    ("status_code", "error_code", "message", "public_message"),
    [
        (401, "invalid_api_key", "Invalid key AIza0000000000000000000000000000000000000", "Gemini rejected the server credentials. Check GEMINI_API_KEY in backend/.env."),
        (429, "resource_exhausted", "Gemini quota exhausted", "Gemini quota or rate limit was reached. Check your Gemini API quota and try again."),
        (503, "unavailable", "Provider is temporarily unavailable", "Gemini is temporarily unavailable or did not finish before its deadline. Try again shortly."),
        (504, "deadline_exceeded", "Provider deadline expired", "Gemini is temporarily unavailable or did not finish before its deadline. Try again shortly."),
    ],
)
def test_provider_failures_log_redacted_diagnostics_and_return_safe_guidance(
    client, monkeypatch, caplog, status_code, error_code, message, public_message
):
    class ProviderError(Exception):
        pass

    ProviderError.status_code = status_code
    ProviderError.code = error_code
    ProviderError.message = message
    ProviderError.request_id = "gemini_test_request_123"
    api_key = "AIza0000000000000000000000000000000000000"

    monkeypatch.setattr(api, "_ai_connection_status", "not_checked")
    monkeypatch.setattr(api, "ai_is_configured", lambda: True)
    monkeypatch.setattr(api, "ai_configuration", lambda: ("gemini", api_key, "gemini-test-model"))
    monkeypatch.setattr(api, "run_investigation", lambda: (_ for _ in ()).throw(ProviderError()))

    response = client.post(f"/api/incidents/{INCIDENT_ID}/investigate")

    assert response.status_code == 502
    assert response.json()["detail"] == public_message
    assert api_key not in response.text
    assert api_key not in caplog.text
    assert "provider=gemini" in caplog.text
    assert "error_type=ProviderError" in caplog.text
    assert f"status_code={status_code}" in caplog.text
    assert f"error_code={error_code}" in caplog.text
    assert "request_id=gemini_test_request_123" in caplog.text
    assert "api_key_present=True" in caplog.text
    assert "model=gemini-test-model" in caplog.text
    assert client.get("/api/health").json()["ai_connection_status"] == "failed"


def test_investigation_timeout_has_safe_actionable_public_message(client, monkeypatch):
    class APITimeoutError(Exception):
        pass

    monkeypatch.setattr(api, "ai_is_configured", lambda: True)
    monkeypatch.setattr(api, "ai_configuration", lambda: ("gemini", "test-key", "gemini-test-model"))
    monkeypatch.setattr(api, "run_investigation", lambda: (_ for _ in ()).throw(APITimeoutError("slow")))

    response = client.post(f"/api/incidents/{INCIDENT_ID}/investigate")

    assert response.status_code == 502
    assert response.json()["detail"] == (
        "Gemini did not finish within the configured timeout. The provider may be under load; retry later."
    )
    assert "test-key" not in response.text


def test_google_sdk_server_error_code_maps_to_safe_outage_message(client, monkeypatch, caplog):
    class ServerError(Exception):
        code = 503

    monkeypatch.setattr(api, "ai_is_configured", lambda: True)
    monkeypatch.setattr(api, "ai_configuration", lambda: ("gemini", "test-key", "gemini-test-model"))
    monkeypatch.setattr(api, "run_investigation", lambda: (_ for _ in ()).throw(ServerError("overloaded")))

    response = client.post(f"/api/incidents/{INCIDENT_ID}/investigate")

    assert response.status_code == 502
    assert response.json()["detail"] == (
        "Gemini is temporarily unavailable or did not finish before its deadline. Try again shortly."
    )
    assert "status_code=503" in caplog.text


def test_invalid_timeout_configuration_returns_safe_setting_guidance(client, monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-test-model")
    monkeypatch.setenv("GEMINI_TIMEOUT_SECONDS", "forever")
    monkeypatch.setattr(api, "ai_is_configured", lambda: True)

    response = client.post(f"/api/incidents/{INCIDENT_ID}/investigate")

    assert response.status_code == 502
    assert response.json()["detail"] == (
        "GEMINI_TIMEOUT_SECONDS must be a whole number between 10 and 120."
    )
    assert "test-key" not in response.text


def test_invalid_retry_configuration_returns_safe_setting_guidance(client, monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-test-model")
    monkeypatch.setenv("GEMINI_MAX_RETRIES", "3")
    monkeypatch.setattr(api, "ai_is_configured", lambda: True)

    response = client.post(f"/api/incidents/{INCIDENT_ID}/investigate")

    assert response.status_code == 502
    assert response.json()["detail"] == (
        "GEMINI_MAX_RETRIES must be a whole number between 0 and 2."
    )
    assert "test-key" not in response.text
