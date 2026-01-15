"""
Health check and system status routes.
"""
from datetime import datetime

from fastapi import APIRouter

from src.core.schemas import HealthCheckResponse

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("", response_model=HealthCheckResponse)
async def health_check() -> HealthCheckResponse:
    """
    Health check endpoint for load balancers and monitoring.
    """
    return HealthCheckResponse(
        status="healthy",
        version="0.1.0",
        timestamp=datetime.utcnow()
    )


@router.get("/ready")
async def readiness_check() -> dict[str, str]:
    """
    Readiness check for Kubernetes probes.
    TODO: Add database and Redis connectivity checks.
    """
    return {"status": "ready"}
