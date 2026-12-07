"""Tests for Phase 1 health endpoints, configuration, and error handling."""

from fastapi.testclient import TestClient

from app.api.v1.health import get_health_service
from app.core.config import Settings, load_profile_config
from app.schemas.health import DependencyCheck
from app.services.health_service import HealthService


class HealthyStubHealthService(HealthService):
    """Stub HealthService simulating healthy PostgreSQL, pgvector, and Redis."""

    def check_postgres(self) -> DependencyCheck:
        return DependencyCheck(
            status="healthy", latency_ms=1.2, detail="PostgreSQL connection successful"
        )

    def check_pgvector(self) -> DependencyCheck:
        return DependencyCheck(
            status="healthy", latency_ms=0.8, detail="pgvector extension v0.7.4 active"
        )

    def check_redis(self) -> DependencyCheck:
        return DependencyCheck(status="healthy", latency_ms=0.5, detail="Redis PING successful")


class DegradedStubHealthService(HealthService):
    """Stub HealthService simulating an unreachable PostgreSQL dependency."""

    def check_postgres(self) -> DependencyCheck:
        return DependencyCheck(status="unhealthy", detail="PostgreSQL connection unavailable")

    def check_pgvector(self) -> DependencyCheck:
        return DependencyCheck(status="unhealthy", detail="Unable to verify pgvector extension")

    def check_redis(self) -> DependencyCheck:
        return DependencyCheck(status="healthy", latency_ms=0.6, detail="Redis PING successful")


def test_root_endpoint(client: TestClient) -> None:
    """Root endpoint should return service metadata and docs links."""
    response = client.get("/")
    assert response.status_code == 200
    payload = response.json()
    assert payload["service"] == "CareerPilot AI"
    assert payload["docs"] == "/docs"
    assert payload["health"] == "/api/v1/health"


def test_liveness_endpoint(client: TestClient) -> None:
    """Liveness check should succeed independently of backing infrastructure."""
    response = client.get("/api/v1/health/live")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["service"] == "CareerPilot AI"
    assert "timestamp" in payload


def test_readiness_healthy(client: TestClient) -> None:
    """Readiness check returns 200 when PostgreSQL, pgvector, and Redis are healthy."""
    client.app.dependency_overrides[get_health_service] = lambda: HealthyStubHealthService(
        Settings()
    )

    response = client.get("/api/v1/health/ready")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "healthy"
    assert set(payload["dependencies"].keys()) == {"postgres", "pgvector", "redis"}
    assert all(dep["status"] == "healthy" for dep in payload["dependencies"].values())


def test_readiness_degraded_returns_503_without_secrets(client: TestClient) -> None:
    """Readiness check returns 503 when a dependency fails and never leaks credentials."""
    secret_settings = Settings(
        postgres_password="super_secret_password_123",
        database_url="postgresql+psycopg://user:super_secret_password_123@db:5432/app",
    )
    client.app.dependency_overrides[get_health_service] = lambda: DegradedStubHealthService(
        secret_settings
    )

    response = client.get("/api/v1/health")
    assert response.status_code == 503
    payload = response.json()
    assert payload["status"] == "degraded"
    assert payload["dependencies"]["postgres"]["status"] == "unhealthy"
    assert "super_secret_password_123" not in response.text


def test_unhandled_exception_does_not_leak_traceback(client: TestClient) -> None:
    """Unhandled exceptions should return sanitized 500 JSON without tracebacks."""

    @client.app.get("/api/v1/test-crash")
    def crash_route() -> None:
        raise RuntimeError("sensitive internal detail: db_password=xyz")

    response = client.get("/api/v1/test-crash")
    assert response.status_code == 500
    assert response.json() == {"detail": "An internal server error occurred."}
    assert "Traceback" not in response.text
    assert "db_password" not in response.text


def test_load_default_profile_config() -> None:
    """Default YAML profile config should load skills, preferences, and scoring weights."""
    profile = load_profile_config()
    assert profile
    assert "skills" in profile
    assert "preferences" in profile
    weights = profile.get("scoring_weights", {})
    assert round(sum(float(v) for v in weights.values()), 6) == 1.0
