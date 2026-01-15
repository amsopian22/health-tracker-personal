"""
SQLModel database models for PostgreSQL.
Follows Clean Architecture - separate from Pydantic API schemas.
"""
from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4

from sqlmodel import Field, SQLModel, Relationship


# ============================================================================
# User Model
# ============================================================================

from enum import Enum

# ... existing imports ...

class UserRole(str, Enum):
    ADMIN = "admin"
    DOCTOR = "doctor"
    USER = "user"


# ============================================================================
# User Model
# ============================================================================

class User(SQLModel, table=True):
    """
    User profile linked to wearable device.
    """
    __tablename__ = "users"
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    device_id: str = Field(index=True, unique=True, max_length=100)
    email: Optional[str] = Field(default=None, unique=True, index=True, max_length=255)
    name: Optional[str] = Field(default=None, max_length=100)
    hashed_password: Optional[str] = Field(default=None, max_length=255)
    is_active: bool = Field(default=True)
    is_superuser: bool = Field(default=False)
    role: str = Field(default=UserRole.USER.value, description="User role: admin, doctor, user")
    
    # Profile data for personalization
    age: Optional[int] = Field(default=None, ge=1, le=120)
    weight_kg: Optional[float] = Field(default=None, ge=20, le=300)
    height_cm: Optional[float] = Field(default=None, ge=50, le=250)
    activity_level: Optional[str] = Field(default="moderate", max_length=20)
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    sensor_data: list["SensorData"] = Relationship(back_populates="user")
    recommendations: list["RecommendationLog"] = Relationship(back_populates="user")


# ============================================================================
# Sensor Data Model
# ============================================================================

class SensorData(SQLModel, table=True):
    """
    Wearable sensor data storage.
    Optimized for time-series queries with timestamp indexing.
    
    Design Decision:
    - Separate table for each data type would be more normalized
    - But single table is more efficient for batch inserts and readiness calculations
    - Parquet export handles analytical queries efficiently
    """
    __tablename__ = "sensor_data"
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", index=True)
    
    # Core metrics (Fitbit compatible)
    heart_rate: int = Field(ge=30, le=250)
    steps: int = Field(ge=0)
    calories_burned: float = Field(ge=0)
    sleep_minutes: int = Field(default=0, ge=0, le=1440)
    
    # Advanced metrics (optional)
    hrv_ms: Optional[float] = Field(default=None, ge=0)  # Heart Rate Variability
    spo2: Optional[float] = Field(default=None, ge=70, le=100)  # Blood Oxygen
    
    # Computed scores (cached for performance)
    readiness_score: Optional[float] = Field(default=None, ge=0, le=100)
    
    # Metadata
    device_id: str = Field(max_length=100)
    timestamp: datetime = Field(default_factory=datetime.utcnow, index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    user: Optional[User] = Relationship(back_populates="sensor_data")


# ============================================================================
# Recommendation Log Model
# ============================================================================

class RecommendationLog(SQLModel, table=True):
    """
    Log of generated nutrition recommendations.
    Used for tracking, analytics, and model improvement.
    """
    __tablename__ = "recommendation_logs"
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", index=True)
    
    # Readiness context
    readiness_score: float = Field(ge=0, le=100)
    sleep_score: float = Field(ge=0, le=100)
    activity_score: float = Field(ge=0, le=100)
    recovery_score: float = Field(ge=0, le=100)
    
    # Recommendation details
    recommendation_type: str = Field(max_length=50)  # hydration, protein, carbs, rest
    title: str = Field(max_length=200)
    description: str = Field(max_length=1000)
    priority: int = Field(ge=1, le=5)
    
    # Tracking
    was_followed: Optional[bool] = Field(default=None)
    feedback_score: Optional[int] = Field(default=None, ge=1, le=5)
    
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)
    
    # Relationships
    user: Optional[User] = Relationship(back_populates="recommendations")


# ============================================================================
# Utility Models (Non-table)
# ============================================================================

class SensorDataCreate(SQLModel):
    """Schema for creating sensor data without id."""
    user_id: UUID
    heart_rate: int
    steps: int
    calories_burned: float
    sleep_minutes: int = 0
    hrv_ms: Optional[float] = None
    spo2: Optional[float] = None
    device_id: str
    timestamp: datetime
