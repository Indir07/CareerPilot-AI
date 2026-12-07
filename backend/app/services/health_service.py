"""Health verification service for PostgreSQL, pgvector, and Redis."""

from datetime import UTC, datetime
import time

import redis
from sqlalchemy import text

from app.core.config import Settings
from app.core.logging import get_logger
from app.database.session import get_engine
from app.schemas.health import DependencyCheck, LivenessResponse, ReadinessResponse

logger = get_logger(__name__)


class HealthService:
    """Checks liveness and readiness of core backend dependencies."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def get_liveness(self) -> LivenessResponse:
        """Return basic process liveness metadata without hitting external services."""
        return LivenessResponse(
            status="ok",
            service=self._settings.app_name,
            version=self._settings.app_version,
            environment=self._settings.app_env,
            timestamp=datetime.now(UTC),
        )

    def check_postgres(self) -> DependencyCheck:
        """Verify PostgreSQL connectivity using a lightweight SELECT 1 query."""
        started = time.perf_counter()
        try:
            engine = get_engine()
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            elapsed_ms = round((time.perf_counter() - started) * 1000, 2)
            return DependencyCheck(
                status="healthy",
                latency_ms=elapsed_ms,
                detail="PostgreSQL connection successful",
            )
        except Exception as exc:
            logger.warning("postgres_health_check_failed", error_type=type(exc).__name__)
            return DependencyCheck(
                status="unhealthy",
                detail="PostgreSQL connection unavailable",
            )

    def check_pgvector(self) -> DependencyCheck:
        """Verify that the pgvector extension is installed in the active database."""
        started = time.perf_counter()
        try:
            engine = get_engine()
            with engine.connect() as conn:
                version = conn.execute(
                    text("SELECT extversion FROM pg_extension WHERE extname = 'vector'")
                ).scalar_one_or_none()
            elapsed_ms = round((time.perf_counter() - started) * 1000, 2)
            if version is None:
                return DependencyCheck(
                    status="unhealthy",
                    latency_ms=elapsed_ms,
                    detail="pgvector extension not installed",
                )
            return DependencyCheck(
                status="healthy",
                latency_ms=elapsed_ms,
                detail=f"pgvector extension v{version} active",
            )
        except Exception as exc:
            logger.warning("pgvector_health_check_failed", error_type=type(exc).__name__)
            return DependencyCheck(
                status="unhealthy",
                detail="Unable to verify pgvector extension",
            )

    def check_redis(self) -> DependencyCheck:
        """Verify Redis connectivity with a short-timeout PING command."""
        started = time.perf_counter()
        client: redis.Redis | None = None
        try:
            client = redis.Redis.from_url(
                self._settings.effective_redis_url,
                socket_connect_timeout=2,
                socket_timeout=2,
            )
            pong = client.ping()
            elapsed_ms = round((time.perf_counter() - started) * 1000, 2)
            if pong:
                return DependencyCheck(
                    status="healthy",
                    latency_ms=elapsed_ms,
                    detail="Redis PING successful",
                )
            return DependencyCheck(
                status="unhealthy",
                latency_ms=elapsed_ms,
                detail="Redis did not acknowledge PING",
            )
        except Exception as exc:
            logger.warning("redis_health_check_failed", error_type=type(exc).__name__)
            return DependencyCheck(
                status="unhealthy",
                detail="Redis connection unavailable",
            )
        finally:
            if client is not None:
                client.close()

    def get_readiness(self) -> ReadinessResponse:
        """Aggregate dependency health checks for PostgreSQL, pgvector, and Redis."""
        dependencies = {
            "postgres": self.check_postgres(),
            "pgvector": self.check_pgvector(),
            "redis": self.check_redis(),
        }
        all_healthy = all(dep.status == "healthy" for dep in dependencies.values())
        return ReadinessResponse(
            status="healthy" if all_healthy else "degraded",
            service=self._settings.app_name,
            version=self._settings.app_version,
            environment=self._settings.app_env,
            timestamp=datetime.now(UTC),
            dependencies=dependencies,
        )
