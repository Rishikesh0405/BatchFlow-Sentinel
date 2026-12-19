"""Synthetic incident API with optional AI analysis and simulated approvals."""

from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator

from .approvals import list_approvals, record_approval
from .fixtures import INCIDENT_ID, get_incident_detail, get_incident_summaries
from .investigation import ai_is_configured, run_investigation

app = FastAPI(
    title="BatchFlow Sentinel API",
    description="Synthetic file-batch incident investigation demo with no recovery executor.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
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
    return {
        "status": "ok",
        "mode": "synthetic-demo-no-executor",
        "ai_available": ai_is_configured(),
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
    if incident_id != INCIDENT_ID:
        raise HTTPException(status_code=404, detail="Incident not found")
    if not ai_is_configured():
        raise HTTPException(status_code=503, detail="AI provider is not configured")
    try:
        return run_investigation()
    except Exception as exc:
        # Keep provider details and request content out of the public response.
        raise HTTPException(status_code=502, detail="AI investigation could not be completed") from exc


@app.post("/api/incidents/{incident_id}/approval", tags=["approvals"])
def create_approval(incident_id: str, request: ApprovalRequest) -> dict:
    if incident_id != INCIDENT_ID:
        raise HTTPException(status_code=404, detail="Incident not found")
    return record_approval(incident_id, request.decision, request.rationale)
