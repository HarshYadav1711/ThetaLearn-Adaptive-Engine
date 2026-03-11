"""Health check service (no DB dependency for liveness)."""

from app import __version__
from app.models.schemas import HealthResponse


def health_check() -> HealthResponse:
    """Return application health status and version."""
    return HealthResponse(status="ok", version=__version__)
