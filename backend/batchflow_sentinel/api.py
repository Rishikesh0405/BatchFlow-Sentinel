"""Read-only HTTP API for the local synthetic incident demo."""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .fixtures import INCIDENT_ID, get_incident_detail, get_incident_summaries

app = FastAPI(
    title="BatchFlow Sentinel API",
    description="Read-only, synthetic file-batch incident investigation demo.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["Content-Type"],
)


@app.get("/api/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok", "mode": "synthetic-read-only-demo"}


@app.get("/api/incidents", tags=["incidents"])
def list_incidents() -> dict[str, list[dict]]:
    return {"items": get_incident_summaries()}


@app.get("/api/incidents/{incident_id}", tags=["incidents"])
def incident_detail(incident_id: str) -> dict:
    if incident_id != INCIDENT_ID:
        raise HTTPException(status_code=404, detail="Incident not found")
    return get_incident_detail()
