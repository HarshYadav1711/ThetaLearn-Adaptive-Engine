"""Health check endpoint."""

from fastapi import APIRouter

from app.models.schemas import HealthResponse
from app.services.health import health_check

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def read_health() -> HealthResponse:
    """Liveness/readiness check. Does not depend on MongoDB."""
    return health_check()
