"""Health check API endpoints."""

from fastapi import APIRouter, Depends, Response, status

from app.core.config import Settings, get_settings
from app.schemas.health import LivenessResponse, ReadinessResponse
from app.services.health_service import HealthService

router = APIRouter(prefix="/health", tags=["Health"])


def get_health_service(settings: Settings = Depends(get_settings)) -> HealthService:
    """Dependency provider for HealthService."""
    return HealthService(settings=settings)


@router.get(
    "/live",
    response_model=LivenessResponse,
    status_code=status.HTTP_200_OK,
    summary="Liveness check",
)
def liveness_check(
    health_service: HealthService = Depends(get_health_service),
) -> LivenessResponse:
    """Confirm that the FastAPI process is alive and responding."""
    return health_service.get_liveness()


@router.get(
    "/ready",
    response_model=ReadinessResponse,
    summary="Readiness check",
    responses={
        status.HTTP_200_OK: {"description": "All core dependencies are healthy"},
        status.HTTP_503_SERVICE_UNAVAILABLE: {
            "description": "One or more dependencies are degraded"
        },
    },
)
def readiness_check(
    response: Response,
    health_service: HealthService = Depends(get_health_service),
) -> ReadinessResponse:
    """Check PostgreSQL, pgvector, and Redis readiness."""
    result = health_service.get_readiness()
    if result.status != "healthy":
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return result


@router.get(
    "",
    response_model=ReadinessResponse,
    summary="Combined system health",
)
def combined_health(
    response: Response,
    health_service: HealthService = Depends(get_health_service),
) -> ReadinessResponse:
    """Alias for readiness check exposing component-level dependency status."""
    result = health_service.get_readiness()
    if result.status != "healthy":
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return result
