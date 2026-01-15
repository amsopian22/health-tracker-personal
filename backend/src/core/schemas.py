"""
Pydantic schemas for API request/response validation.
Separate from SQLModel to follow Clean Architecture principles.
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator


# ============================================================================
# Sensor Data Schemas
# ============================================================================

class SensorDataInput(BaseModel):
    """
    Input schema for sensor data ingestion.
    Supports Fitbit-compatible data format.
    """
    heart_rate: int = Field(..., ge=30, le=250, description="Heart rate in BPM")
    steps: int = Field(..., ge=0, description="Step count")
    calories_burned: float = Field(..., ge=0, description="Calories burned")
    sleep_minutes: int = Field(default=0, ge=0, le=1440, description="Sleep duration in minutes")
    hrv_ms: Optional[float] = Field(default=None, ge=0, description="Heart rate variability in ms")
    spo2: Optional[float] = Field(default=None, ge=70, le=100, description="Blood oxygen percentage")
    device_id: str = Field(..., min_length=1, max_length=100)
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    @field_validator("heart_rate")
    @classmethod
    def validate_heart_rate(cls, v: int) -> int:
        """Validate heart rate is within physiological range."""
        if v < 30 or v > 250:
            raise ValueError("Heart rate must be between 30 and 250 BPM")
        return v


class SensorDataBatch(BaseModel):
    """Batch input for multiple sensor readings."""
    readings: list[SensorDataInput] = Field(..., min_length=1, max_length=1000)


# ============================================================================
# Readiness Score Schemas
# ============================================================================

class ReadinessScoreOutput(BaseModel):
    """
    Output schema for computed readiness score.
    Score range: 0-100 (higher = better readiness)
    """
    overall_score: float = Field(..., ge=0, le=100)
    sleep_score: float = Field(..., ge=0, le=100)
    activity_score: float = Field(..., ge=0, le=100)
    recovery_score: float = Field(..., ge=0, le=100)
    hrv_score: Optional[float] = Field(default=None, ge=0, le=100)
    
    # Statistical metadata
    z_scores: dict[str, float] = Field(default_factory=dict)
    anomalies_detected: list[str] = Field(default_factory=list)
    
    computed_at: datetime = Field(default_factory=datetime.utcnow)


# ============================================================================
# Recommendation Schemas
# ============================================================================

class NutritionRecommendation(BaseModel):
    """Nutrition recommendation based on readiness score."""
    recommendation_type: str = Field(..., description="e.g., 'hydration', 'protein', 'carbs'")
    title: str
    description: str
    priority: int = Field(..., ge=1, le=5, description="1=highest priority")
    calories_target: Optional[int] = None
    macros: Optional[dict[str, float]] = None


class IngestResponse(BaseModel):
    """
    Complete response from sensor ingestion endpoint.
    Contains readiness score and personalized recommendations.
    """
    success: bool
    message: str
    readiness: ReadinessScoreOutput
    recommendations: list[NutritionRecommendation]
    processing_time_ms: float
    sensor_data: Optional[dict] = None


# ============================================================================
# Health Check Schemas
# ============================================================================

class HealthCheckResponse(BaseModel):
    """API health check response."""
    status: str = "healthy"
    version: str = "0.1.0"
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# ============================================================================
# Authentication Schemas
# ============================================================================

from uuid import UUID

class UserBase(BaseModel):
    email: Optional[str] = Field(default=None, description="User email address")
    name: Optional[str] = None
    age: Optional[int] = None
    weight_kg: Optional[float] = None
    height_cm: Optional[float] = None
    activity_level: Optional[str] = "moderate"
    role: str = "user"

class UserCreate(UserBase):
    email: str = Field(..., description="User email address") # Required for registration
    password: str = Field(..., min_length=8, description="Password (min 8 chars)")
    device_id: str = Field(..., description="Wearable Device ID")

class UserLogin(BaseModel):
    email: str
    password: str

class UserResponse(UserBase):
    id: UUID
    device_id: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class GoogleLogin(BaseModel):
    id_token: str
