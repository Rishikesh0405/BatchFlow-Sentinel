"""Synthetic incident API with optional AI analysis and simulated approvals."""

import logging
import os
import re
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator

from .approvals import list_approvals, record_approval
from .fixtures import INCIDENT_ID, get_incident_detail, get_incident_summaries
from .investigation import ai_configuration, ai_is_configured, run_investigation

logger = logging.getLogger(__name__)
_ai_connection_status = "not_checked"


def load_local_environment(project_root: Path | None = None) -> None:
    root = project_root or Path(__file__).resolve().parents[2]
    for env_path in (root / ".env", root / "backend" / ".env"):
        if not env_path.is_file():
            continue
        for line in env_path.read_text(encoding="utf-8-sig").splitlines():
            entry = line.strip()
            if not entry or entry.startswith("#"):
                continue
            if entry.startswith("export "):
                entry = entry[7:].lstrip()
            name, separator, value = entry.partition("=")
            name = name.strip()
            if not separator or name not in {
                "AI_PROVIDER",
                "GEMINI_API_KEY",
                "GEMINI_MODEL",
                "GEMINI_TIMEOUT_SECONDS",
                "GEMINI_MAX_RETRIES",
            } or name in os.environ:
                continue
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
                value = value[1:-1]
            elif " #" in value:
                value = value.split(" #", 1)[0].rstrip()
            os.environ[name] = value


load_local_environment()


def _safe_provider_message(exc: Exception, api_key: str | None) -> str:
    message = getattr(exc, "message", None)
    body = getattr(exc, "body", None)
    if not message and isinstance(body, dict):
        error = body.get("error")
        if isinstance(error, dict):
            message = error.get("message")
    if not message:
        message = type(exc).__name__
    safe_message = str(message)
    if api_key:
        safe_message = safe_message.replace(api_key, "[REDACTED]")
    safe_message = re.sub(r"(?i)(bearer\s+)[^\s,;]+", r"\1[REDACTED]", safe_message)
    safe_message = re.sub(r"(?i)\bsk-(?:proj-)?[A-Za-z0-9_-]{12,}\b", "[REDACTED]", safe_message)
    safe_message = re.sub(r"\bAIza[0-9A-Za-z_-]{20,}\b", "[REDACTED]", safe_message)
    return safe_message[:500]


def _provider_status_code(exc: Exception) -> int | None:
    status_code = getattr(exc, "status_code", None)
    if status_code is None and isinstance(getattr(exc, "code", None), int):
        # google-genai ServerError exposes the HTTP status as `code`.
        status_code = exc.code
    return status_code if isinstance(status_code, int) else None



def _public_provider_error(exc: Exception) -> str:
    """Return actionable provider guidance without exposing raw provider details."""
    status_code = _provider_status_code(exc)
    error_type = type(exc).__name__
    if "Timeout" in error_type:
        return "Gemini did not finish within the configured timeout. The provider may be under load; retry later."
    if "Connection" in error_type:
        return "The API server could not connect to Gemini. Check its network connection and try again."
    if isinstance(exc, ValueError) and "GEMINI_TIMEOUT_SECONDS" in str(exc):
        return "GEMINI_TIMEOUT_SECONDS must be a whole number between 10 and 120."
    if isinstance(exc, ValueError) and "GEMINI_MAX_RETRIES" in str(exc):
        return "GEMINI_MAX_RETRIES must be a whole number between 0 and 2."
    if status_code in {401, 403}:
        return "Gemini rejected the server credentials. Check GEMINI_API_KEY in backend/.env."
    if status_code == 429:
        return "Gemini quota or rate limit was reached. Check your Gemini API quota and try again."
    if status_code in {500, 502, 503, 504}:
        return "Gemini is temporarily unavailable or did not finish before its deadline. Try again shortly."
    return "Gemini investigation could not be completed. Check the API server logs for safe diagnostics."

app = FastAPI(
    title="BatchFlow Sentinel API",
    description="Synthetic file-batch incident investigation demo with no recovery executor.",
    version="0.1.0",
)

def require_writable_demo() -> None:
    if os.getenv("DEMO_READ_ONLY", "false").lower() == "true":
        raise HTTPException(
            status_code=403,
            detail="This public demo is currently read-only.",
        )

allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://batch-flow-sentinel.vercel.app",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


class ApprovalRequest(BaseModel):
    decision: Literal["approve", "reject"]
    rationale: str = Field(min_length=5, max_length=500)

    @field_validator("rationale", mode="before")
    @classmethod
    def strip_rationale(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip()
        return value


@app.get("/api/health", tags=["system"])
def health() -> dict[str, str | bool]:
    provider, _, _ = ai_configuration()
    configured = ai_is_configured()
    return {
        "status": "ok",
        "mode": "synthetic-demo-no-executor",
        "ai_available": configured,
        "ai_configured": configured,
        "ai_provider": provider,
        "ai_connection_status": _ai_connection_status if configured else "unavailable",
    }


@app.get("/api/incidents", tags=["incidents"])
def list_incidents() -> dict[str, list[dict]]:
    return {"items": get_incident_summaries()}


@app.get("/api/incidents/{incident_id}", tags=["incidents"])
def incident_detail(incident_id: str) -> dict:
    if incident_id != INCIDENT_ID:
        raise HTTPException(status_code=404, detail="Incident not found")
    detail = get_incident_detail()
    detail["approvals"] = list_approvals(incident_id)
    return detail


@app.post("/api/incidents/{incident_id}/investigate", tags=["investigation"])
def investigate_incident(incident_id: str) -> dict:
    require_writable_demo()
    global _ai_connection_status
    if incident_id != INCIDENT_ID:
        raise HTTPException(status_code=404, detail="Incident not found")
    if not ai_is_configured():
        _ai_connection_status = "unavailable"
        raise HTTPException(status_code=503, detail="AI provider is not configured")
    try:
        result = run_investigation()
        _ai_connection_status = "connected"
        return result
    except Exception as exc:
        # Keep provider details and request content out of the public response.
        _ai_connection_status = "failed"
        provider, api_key, model = ai_configuration()
        body = getattr(exc, "body", None)
        body_error = body.get("error") if isinstance(body, dict) else None
        error_code = getattr(exc, "code", None)
        if error_code is None and isinstance(body_error, dict):
            error_code = body_error.get("code")
        logger.warning(
            "AI investigation failed (provider=%s api_key_present=%s model=%s error_type=%s status_code=%s error_code=%s request_id=%s error_message=%s)",
            provider,
            bool(api_key),
            model or "not configured",
            type(exc).__name__,
            _provider_status_code(exc),
            error_code,
            getattr(exc, "request_id", None),
            _safe_provider_message(exc, api_key),
        )
        raise HTTPException(status_code=502, detail=_public_provider_error(exc)) from exc


@app.post("/api/incidents/{incident_id}/approval", tags=["approvals"])
def create_approval(incident_id: str, request: ApprovalRequest) -> dict:
    require_writable_demo()
    if incident_id != INCIDENT_ID:
        raise HTTPException(status_code=404, detail="Incident not found")
    return record_approval(incident_id, request.decision, request.rationale)
