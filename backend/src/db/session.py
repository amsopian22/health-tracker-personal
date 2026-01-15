"""
Async database session management.
Uses SQLAlchemy async engine with connection pooling optimized for 8GB RAM.
"""
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel

from src.core.config import get_settings

settings = get_settings()

# ============================================================================
# Engine Configuration
# ============================================================================

# Prepare engine arguments
engine_args = {
    "echo": settings.debug,
}

# Add connection pool settings only for non-SQLite databases
# SQLite (aiosqlite) throws TypeError if these are passed
if not settings.database_url.startswith("sqlite"):
    engine_args["pool_size"] = settings.db_pool_size
    engine_args["max_overflow"] = settings.db_max_overflow
    engine_args["pool_pre_ping"] = True

engine = create_async_engine(
    settings.database_url,
    **engine_args
)

# Async session factory
async_session_factory = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


# ============================================================================
# Session Management
# ============================================================================

@asynccontextmanager
async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Async context manager for database sessions.
    Ensures proper cleanup on exit.
    
    Usage:
        async with get_session() as session:
            result = await session.execute(query)
    """
    session = async_session_factory()
    try:
        yield session
        await session.commit()
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency for database sessions.
    
    Usage:
        @router.get("/items")
        async def get_items(db: AsyncSession = Depends(get_db)):
            ...
    """
    async with get_session() as session:
        yield session


# ============================================================================
# Database Lifecycle
# ============================================================================

async def init_db() -> None:
    """
    Initialize database tables.
    Called on application startup.
    """
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)


async def close_db() -> None:
    """
    Close database connections.
    Called on application shutdown.
    """
    await engine.dispose()
