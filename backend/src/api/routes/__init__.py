"""API routes module."""
from src.api.routes.health import router as health_router
from src.api.routes.sensor import router as sensor_router

__all__ = ["health_router", "sensor_router"]
