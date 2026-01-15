"""
API Dependencies for FastAPI dependency injection.
"""
from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config import Settings, get_settings
from src.db.session import get_db
from src.ml_logic.engine import ReadinessEngine

# Type aliases for cleaner route signatures
DBSession = Annotated[AsyncSession, Depends(get_db)]
SettingsDep = Annotated[Settings, Depends(get_settings)]


# Singleton engine instance (memory optimization)
_engine_instance: ReadinessEngine | None = None


def get_readiness_engine() -> ReadinessEngine:
    """
    Get or create ReadinessEngine singleton.
    Avoids repeated instantiation for memory efficiency.
    """
    global _engine_instance
    if _engine_instance is None:
        _engine_instance = ReadinessEngine()
    return _engine_instance


ReadinessEngineDep = Annotated[ReadinessEngine, Depends(get_readiness_engine)]


# ============================================================================
# Auth Dependencies
# ============================================================================
from fastapi import HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from pydantic import ValidationError
from sqlmodel import select

from src.core.security import ALGORITHM
from src.db.models import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

async def get_current_user(
    db: DBSession, token: Annotated[str, Depends(oauth2_scheme)]
) -> User:
    """
    Validate JWT token and return current user.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
from uuid import UUID

# ... imports ...

async def get_current_user(
    db: DBSession, token: Annotated[str, Depends(oauth2_scheme)]
) -> User:
    # ... (existing code) ...
    
    try:
        settings = get_settings()
        payload = jwt.decode(token, settings.secret_key, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except (JWTError, ValidationError):
        raise credentials_exception
        
    # Convert string to UUID for SQLAlchemy
    user = await db.scalar(select(User).where(User.id == UUID(user_id)))
    if user is None:
        raise credentials_exception
    if user is None:
        raise credentials_exception
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
        
    return user

    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


class RoleChecker:
    def __init__(self, allowed_roles: list[str]):
        self.allowed_roles = allowed_roles

    def __call__(self, user: User = Depends(get_current_user)):
        if user.role not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, 
                detail="Operation not permitted"
            )
        return user


async def get_current_active_superuser(
    current_user: CurrentUser,
) -> User:
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=400, detail="The user doesn't have enough privileges"
        )
    return current_user

