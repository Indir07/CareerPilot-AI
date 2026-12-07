"""Health check response schemas."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class LivenessResponse(BaseModel):
    """Lightweight liveness probe response."""

    status: Literal["ok"] = "ok"
    service: str
    version: str
    environment: str
    timestamp: datetime


class DependencyCheck(BaseModel):
    """Health status for an individual infrastructure dependency."""

    status: Literal["healthy", "unhealthy"]
    latency_ms: float | None = Field(default=None, ge=0.0)
    detail: str | None = None


class ReadinessResponse(BaseModel):
    """Aggregated readiness probe response across core infrastructure."""

    status: Literal["healthy", "degraded"]
    service: str
    version: str
    environment: str
    timestamp: datetime
    dependencies: dict[str, DependencyCheck]
