"""
Lazarus-Twin: Pydantic Validation Schemas (Day 13).
Enforces strict type safety and schema validation across all
telemetry, incident, and configuration event payloads.
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator


class HealthResponse(BaseModel):
    """Schema for root API service heartbeat."""
    model_config = ConfigDict(extra="forbid")

    status: str = Field(default="ok", description="Service health state")
    service: str = Field(default="lazarus-twin", description="Component name")
    version: str = Field(default="0.1.0", description="Semver version string")
    uptime_seconds: float = Field(ge=0.0, description="Daemon run time in seconds")


class MetricCreateRequest(BaseModel):
    """Schema for registering a hardware telemetry reading."""
    model_config = ConfigDict(extra="forbid")

    cpu_percent: float = Field(ge=0.0, le=100.0, description="Host CPU utilization percent (0-100)")
    ram_percent: float = Field(ge=0.0, le=100.0, description="Virtual memory utilization percent (0-100)")
    ram_used_mb: float = Field(ge=0.0, description="Used RAM in mebibytes")
    swap_percent: float = Field(ge=0.0, le=100.0, description="Swap memory utilization percent (0-100)")
    timestamp: Optional[float] = Field(default=None, description="UNIX epoch timestamp in seconds")


class MetricResponse(BaseModel):
    """Schema for retrieved telemetry metrics."""
    id: int
    timestamp: float
    cpu_percent: float
    ram_percent: float
    ram_used_mb: float
    swap_percent: float


class ConfigEventCreateRequest(BaseModel):
    """Schema for logging configuration file modifications and SHA-256 state."""
    model_config = ConfigDict(extra="forbid")

    filepath: str = Field(min_length=1, description="Absolute or relative path to monitored config")
    file_hash: str = Field(
        min_length=64,
        max_length=64,
        pattern="^[a-fA-F0-9]{64}$",
        description="SHA-256 hexadecimal digest",
    )
    diff_summary: Optional[str] = Field(default=None, description="Unified line diff snippet")
    timestamp: Optional[float] = Field(default=None, description="UNIX epoch timestamp in seconds")


class ConfigEventResponse(BaseModel):
    """Schema for retrieved configuration events."""
    id: int
    timestamp: float
    filepath: str
    file_hash: str
    diff_summary: Optional[str] = None


class IncidentCreateRequest(BaseModel):
    """Schema for reporting crash events, RAM anomalies, and tamper detections."""
    model_config = ConfigDict(extra="forbid")

    event_type: str = Field(min_length=2, max_length=50, description="Anomaly category (e.g. RAM_SPIKE, CRASH)")
    severity: str = Field(pattern="^(INFO|WARNING|CRITICAL|ERROR)$", description="Severity grade")
    description: str = Field(min_length=3, description="Diagnostic human-readable explanation")
    timestamp: Optional[float] = Field(default=None, description="UNIX epoch timestamp in seconds")

    @field_validator("severity")
    @classmethod
    def normalize_severity(cls, v: str) -> str:
        return v.upper()


class IncidentResponse(BaseModel):
    """Schema for retrieved incidents."""
    id: int
    timestamp: float
    event_type: str
    severity: str
    description: str
