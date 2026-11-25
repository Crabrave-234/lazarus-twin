"""
Lazarus-Twin: Local REST API Server (Days 12 & 13).
Built with FastAPI & Uvicorn, validated via Pydantic schemas,
and backed by SQLite persistence for live telemetry, spikes, and incidents.
"""

from contextlib import asynccontextmanager
from pathlib import Path
import time
from typing import Any, Dict, List, Optional
from fastapi import FastAPI, HTTPException, Query, status
import uvicorn

import db
from schemas import (
    ConfigEventCreateRequest,
    ConfigEventResponse,
    HealthResponse,
    IncidentCreateRequest,
    IncidentResponse,
    MetricCreateRequest,
    MetricResponse,
)
import telemetry

START_TIME = time.time()


# Ensure database schema is ready immediately and on lifespan
db.init_db()


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db()
    yield


app = FastAPI(
    title="Lazarus-Twin Flight Recorder API",
    description="Autonomous Digital Twin Black-Box Telemetry & Incident Ingestion Service",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/", response_model=HealthResponse, tags=["Health"])
def get_health() -> HealthResponse:
    """Agent health heartbeat and uptime status."""
    return HealthResponse(
        status="ok",
        service="lazarus-twin",
        version="0.1.0",
        uptime_seconds=round(time.time() - START_TIME, 2),
    )


@app.get("/telemetry/live", tags=["Telemetry"])
def get_live_telemetry() -> Dict[str, Any]:
    """Retrieve instantaneous live hardware telemetry from Arch Linux."""
    return telemetry.get_system_resources()


@app.get("/metrics/recent", response_model=List[MetricResponse], tags=["Metrics"])
def get_recent_metrics(
    limit: int = Query(default=10, ge=1, le=100, description="Max rows to return")
) -> List[MetricResponse]:
    """Fetch the latest persisted hardware telemetry metrics from SQLite."""
    rows = db.get_recent_metrics(limit=limit)
    return [MetricResponse(**row) for row in rows]


@app.post("/metrics", status_code=status.HTTP_201_CREATED, tags=["Metrics"])
def create_metric(payload: MetricCreateRequest) -> Dict[str, Any]:
    """
    Ingest a validated hardware telemetry measurement into SQLite.
    Strictly checked by Pydantic (rejects negative RAM, out-of-bounds percent, etc.).
    """
    new_id = db.record_metric(
        cpu_percent=payload.cpu_percent,
        ram_percent=payload.ram_percent,
        ram_used_mb=payload.ram_used_mb,
        swap_percent=payload.swap_percent,
        timestamp=payload.timestamp,
    )
    return {"id": new_id, "status": "recorded", "cpu_percent": payload.cpu_percent, "ram_percent": payload.ram_percent}


@app.get("/metrics/spikes", response_model=List[MetricResponse], tags=["Metrics"])
def get_ram_spikes(
    threshold: float = Query(default=80.0, ge=0.0, le=100.0, description="RAM percentage threshold"),
    limit: int = Query(default=10, ge=1, le=100),
) -> List[MetricResponse]:
    """Retrieve historical telemetry entries exceeding the RAM threshold."""
    rows = db.get_ram_spikes(threshold_percent=threshold, limit=limit)
    return [MetricResponse(**row) for row in rows]


@app.get("/config/events", response_model=List[ConfigEventResponse], tags=["Config Management"])
def get_config_events(
    limit: int = Query(default=10, ge=1, le=100)
) -> List[ConfigEventResponse]:
    """Retrieve recent configuration file change and snapshot events."""
    rows = db.get_recent_config_events(limit=limit)
    return [ConfigEventResponse(**row) for row in rows]


@app.post("/config/events", status_code=status.HTTP_201_CREATED, tags=["Config Management"])
def create_config_event(payload: ConfigEventCreateRequest) -> Dict[str, Any]:
    """
    Register a configuration change event with SHA-256 fingerprint validation.
    """
    new_id = db.record_config_event(
        filepath=payload.filepath,
        file_hash=payload.file_hash,
        diff_summary=payload.diff_summary,
        timestamp=payload.timestamp,
    )
    return {"id": new_id, "status": "recorded", "filepath": payload.filepath}


@app.get("/incidents", response_model=List[IncidentResponse], tags=["Incidents"])
def get_incidents(
    limit: int = Query(default=10, ge=1, le=100)
) -> List[IncidentResponse]:
    """Retrieve recent crash anomalies and detected incident logs."""
    rows = db.get_recent_incidents(limit=limit)
    return [IncidentResponse(**row) for row in rows]


@app.post("/incidents", status_code=status.HTTP_201_CREATED, tags=["Incidents"])
def create_incident(payload: IncidentCreateRequest) -> Dict[str, Any]:
    """
    Ingest a validated incident or anomaly report into SQLite.
    """
    new_id = db.record_incident(
        event_type=payload.event_type,
        severity=payload.severity,
        description=payload.description,
        timestamp=payload.timestamp,
    )
    return {"id": new_id, "status": "recorded", "event_type": payload.event_type, "severity": payload.severity}


if __name__ == "__main__":
    print("[*] Starting Lazarus-Twin local API daemon on http://127.0.0.1:8000...")
    uvicorn.run("api:app", host="127.0.0.1", port=8000, reload=True)
