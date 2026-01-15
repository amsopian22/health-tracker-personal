from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import select

from src.api.deps import DBSession, CurrentUser
from src.core.config import get_settings
from src.core import security, schemas
from src.db.models import User

router = APIRouter()
settings = get_settings()


@router.post("/register", response_model=schemas.UserResponse, status_code=201)
async def register(user_in: schemas.UserCreate, db: DBSession):
    """
    Register a new user.
    """
    # Check if email exists
    existing_user = await db.scalar(
        select(User).where(User.email == user_in.email)
    )
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="User with this email already exists"
        )
        
    # Check if device_id exists
    # Check if device_id exists
    existing_device = await db.scalar(
        select(User).where(User.device_id == user_in.device_id)
    )
    
    if existing_device:
        if existing_device.email:
             # Already fully registered
            raise HTTPException(
                status_code=400,
                detail="Device ID is already registered"
            )
        else:
            # Device exists but unassigned (from sensor ingestion). Update it.
            existing_device.email = user_in.email
            existing_device.name = user_in.name
            existing_device.hashed_password = security.get_password_hash(user_in.password)
            existing_device.age = user_in.age
            existing_device.weight_kg = user_in.weight_kg
            existing_device.height_cm = user_in.height_cm
            existing_device.activity_level = user_in.activity_level
            
            db.add(existing_device)
            await db.commit()
            await db.refresh(existing_device)
            return existing_device
        
    # Create new user
    user = User(
        email=user_in.email,
        name=user_in.name,
        device_id=user_in.device_id,
        hashed_password=security.get_password_hash(user_in.password),
        age=user_in.age,
        weight_kg=user_in.weight_kg,
        height_cm=user_in.height_cm,
        activity_level=user_in.activity_level,
    )
    
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


@router.post("/login", response_model=schemas.Token)
async def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: DBSession
):
    """
    OAuth2 compatible token login, get an access token for future requests.
    """
    user = await db.scalar(
        select(User).where(User.email == form_data.username)
    )
    
    if not user or not security.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=400,
            detail="Incorrect email or password"
        )
        
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
        
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = security.create_access_token(
        subject=user.id, expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
    }


@router.get("/me", response_model=schemas.UserResponse)
async def read_users_me(current_user: CurrentUser):
    """
    Get current execution user.
    """
    return current_user


@router.post("/google", response_model=schemas.Token)
async def google_login(login_data: schemas.GoogleLogin, db: DBSession):
    """
    Login with Google Access Token.
    """
    import httpx
    from uuid import uuid4

    # 1. Verify Token with Google
    async with httpx.AsyncClient() as client:
        # Use tokeninfo endpoint for access_token
        resp = await client.get(
            f"https://www.googleapis.com/oauth2/v3/tokeninfo?access_token={login_data.id_token}"
        )
        if resp.status_code != 200:
             # Fallback: try id_token just in case user sends it
            resp = await client.get(
                f"https://oauth2.googleapis.com/tokeninfo?id_token={login_data.id_token}"
            )
            if resp.status_code != 200:
                raise HTTPException(status_code=400, detail="Invalid Google Token")
        
        payload = resp.json()
        
    # Verify Audience (Optional but recommended)
    if settings.google_client_id and payload.get("aud") != settings.google_client_id:
         raise HTTPException(status_code=400, detail="Invalid Token Audience")

    email = payload.get("email")
    if not email:
        raise HTTPException(status_code=400, detail="Token does not contain email")

    # 2. Check if User Exists
    user = await db.scalar(select(User).where(User.email == email))

    if not user:
        # 3. Register New User
        # We need a unique device_id. For now generate a placeholder.
        # Ideally, user should link device later.
        
        # Check if name is in payload
        name = payload.get("name", email.split("@")[0])
        
        user = User(
            email=email,
            name=name,
            device_id=f"google_{uuid4().hex[:8]}", # Placeholder unique device ID
            hashed_password=security.get_password_hash(uuid4().hex), # Random password
            is_active=True,
            role="user"
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)

    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")

    # 4. Create Access Token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = security.create_access_token(
        subject=user.id, expires_delta=access_token_expires
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
    }
