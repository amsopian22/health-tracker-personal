"""
Hyper-Personalized Health Orchestrator - FastAPI Application

Main entry point for the backend API service.
"""
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.routes import users
from src.api import health_router, sensor_router
from src.api.auth import router as auth_router
from src.core.config import get_settings
from src.db.session import close_db, init_db

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Application lifespan manager.
    Handles startup and shutdown events.
    """
    # Startup
    await init_db()
    yield
    # Shutdown
    await close_db()


# ============================================================================
# Application Factory
# ============================================================================

def create_app() -> FastAPI:
    """
    Application factory pattern for testability.
    """
    app = FastAPI(
        title="Hyper-Personalized Health Orchestrator",
        description="AI-powered health monitoring and nutrition recommendations",
        version="0.1.0",
        lifespan=lifespan,
        docs_url="/docs" if settings.debug else None,
        redoc_url="/redoc" if settings.debug else None,
    )
    
    # CORS configuration
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:3000",  # Next.js dev
            "http://127.0.0.1:3000",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Register routers
    app.include_router(health_router, prefix="/api/v1")
    # Register routers
    app.include_router(health_router, prefix="/api/v1")
    app.include_router(sensor_router, prefix="/api/v1")
    app.include_router(auth_router, prefix="/api/auth", tags=["Authentication"])
    app.include_router(users.router, prefix="/api/v1/users", tags=["Users"])
    
    return app


# Create application instance
app = create_app()


# ============================================================================
# Root Endpoint
# ============================================================================

@app.get("/")
async def root() -> dict[str, str]:
    """Root endpoint with API information."""
    return {
        "name": "Hyper-Personalized Health Orchestrator",
        "version": "0.1.0",
        "docs": "/docs",
    }
