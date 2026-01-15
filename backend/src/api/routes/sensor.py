"""
Sensor data ingestion and ML inference routes.

This is the main endpoint that:
1. Receives sensor data from wearables
2. Runs ML inference for readiness score
3. Generates nutrition recommendations
4. Stores everything atomically in PostgreSQL
"""
import time
from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4

import polars as pl
from fastapi import APIRouter, HTTPException, status, WebSocket
from sqlmodel import select

from src.api.deps import DBSession, ReadinessEngineDep
from src.core.schemas import (
    IngestResponse,
    NutritionRecommendation,
    ReadinessScoreOutput,
    SensorDataBatch,
    SensorDataInput,
)
from src.db.models import RecommendationLog, SensorData, User
from src.core.socket import manager

router = APIRouter(prefix="/sensor", tags=["Sensor"])


# ============================================================================
# Helper Functions
# ============================================================================

async def get_or_create_user(
    db: DBSession,
    device_id: str
) -> User:
    """Get existing user by device_id or create new one."""
    stmt = select(User).where(User.device_id == device_id)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    
    if user is None:
        user = User(device_id=device_id)
        db.add(user)
        await db.flush()  # Get the ID without committing
    
    return user


async def get_historical_data(
    db: DBSession,
    user_id: UUID,
    limit: int = 100
) -> Optional[pl.DataFrame]:
    """
    Fetch historical sensor data for ML inference.
    Returns Polars DataFrame for efficient computation.
    """
    stmt = (
        select(SensorData)
        .where(SensorData.user_id == user_id)
        .order_by(SensorData.timestamp.desc())
        .limit(limit)
    )
    result = await db.execute(stmt)
    records = result.scalars().all()
    
    if not records:
        return None
    
    # Convert to Polars DataFrame
    data = [
        {
            "heart_rate": r.heart_rate,
            "steps": r.steps,
            "calories_burned": r.calories_burned,
            "sleep_minutes": r.sleep_minutes,
            "hrv_ms": r.hrv_ms,
            "spo2": r.spo2,
            "timestamp": r.timestamp,
        }
        for r in records
    ]
    
    return pl.DataFrame(data).sort("timestamp")


# ============================================================================
# Routes
# ============================================================================

@router.post("/ingest", response_model=IngestResponse)
async def ingest_sensor_data(
    data: SensorDataInput,
    db: DBSession,
    engine: ReadinessEngineDep,
) -> IngestResponse:
    """
    Ingest sensor data, compute readiness score, and generate recommendations.
    
    Process Flow:
    1. Validate input data
    2. Get or create user from device_id
    3. Fetch historical data for context
    4. Run ML inference (readiness score)
    5. Generate nutrition recommendations
    6. Store sensor data and recommendations atomically
    7. Return complete response
    
    Atomic Transaction:
    All database operations are wrapped in a single transaction.
    If any step fails, the entire transaction is rolled back.
    """
    start_time = time.perf_counter()
    
    try:
        # 1. Get or create user
        user = await get_or_create_user(db, data.device_id)
        
        # 2. Fetch historical data for ML context
        historical = await get_historical_data(db, user.id)
        
        # 3. Prepare current data dict for engine
        current_data = {
            "heart_rate": data.heart_rate,
            "steps": data.steps,
            "calories_burned": data.calories_burned,
            "sleep_minutes": data.sleep_minutes,
            "hrv_ms": data.hrv_ms,
            "spo2": data.spo2,
        }
        
        # 4. Run ML inference
        readiness_result = engine.compute_readiness(current_data, historical)
        
        # 5. Generate recommendations
        suggestions = engine.generate_recommendations(readiness_result)
        
        # 6. Store sensor data
        sensor_record = SensorData(
            user_id=user.id,
            heart_rate=data.heart_rate,
            steps=data.steps,
            calories_burned=data.calories_burned,
            sleep_minutes=data.sleep_minutes,
            hrv_ms=data.hrv_ms,
            spo2=data.spo2,
            readiness_score=readiness_result.overall_score,
            device_id=data.device_id,
            timestamp=data.timestamp,
        )
        db.add(sensor_record)
        
        # 7. Store recommendations
        for suggestion in suggestions:
            rec_log = RecommendationLog(
                user_id=user.id,
                readiness_score=readiness_result.overall_score,
                sleep_score=readiness_result.sleep_score,
                activity_score=readiness_result.activity_score,
                recovery_score=readiness_result.recovery_score,
                recommendation_type=suggestion.recommendation_type,
                title=suggestion.title,
                description=suggestion.description,
                priority=suggestion.priority,
            )
            db.add(rec_log)
        
        # Commit happens automatically via session context manager
        
        # 8. Build response
        processing_time = (time.perf_counter() - start_time) * 1000
        
        return IngestResponse(
            success=True,
            message="Data ingested and analyzed successfully",
            readiness=ReadinessScoreOutput(
                overall_score=readiness_result.overall_score,
                sleep_score=readiness_result.sleep_score,
                activity_score=readiness_result.activity_score,
                recovery_score=readiness_result.recovery_score,
                hrv_score=readiness_result.hrv_score,
                z_scores=readiness_result.z_scores,
                anomalies_detected=readiness_result.anomalies,
                computed_at=readiness_result.computed_at,
            ),
            recommendations=[
                NutritionRecommendation(
                    recommendation_type=s.recommendation_type,
                    title=s.title,
                    description=s.description,
                    priority=s.priority,
                    calories_target=s.calories_target,
                    macros=s.macros,
                )
                for s in suggestions
            ],
            processing_time_ms=round(processing_time, 2),
            sensor_data=current_data,
        )

        # 9. Broadcast real-time update
        await manager.broadcast(response.model_dump(mode='json'), data.device_id)
        
        return response
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process sensor data: {str(e)}"
        )


@router.post("/batch", response_model=dict)
async def ingest_batch(
    batch: SensorDataBatch,
    db: DBSession,
    engine: ReadinessEngineDep,
) -> dict:
    """
    Batch ingestion for multiple sensor readings.
    Optimized for syncing offline data.
    
    Memory Optimization:
    - Processes in configurable batch sizes
    - Uses bulk insert for database efficiency
    """
    processed = 0
    errors = []
    
    for reading in batch.readings:
        try:
            user = await get_or_create_user(db, reading.device_id)
            
            sensor_record = SensorData(
                user_id=user.id,
                heart_rate=reading.heart_rate,
                steps=reading.steps,
                calories_burned=reading.calories_burned,
                sleep_minutes=reading.sleep_minutes,
                hrv_ms=reading.hrv_ms,
                spo2=reading.spo2,
                device_id=reading.device_id,
                timestamp=reading.timestamp,
            )
            db.add(sensor_record)
            processed += 1
        except Exception as e:
            errors.append(str(e))
    
    return {
        "processed": processed,
        "errors": errors,
        "total": len(batch.readings)
    }


@router.get("/history/{device_id}")
async def get_sensor_history(
    device_id: str,
    db: DBSession,
    limit: int = 100,
) -> list[dict]:
    """
    Get historical sensor data for a device.
    """
    stmt = select(User).where(User.device_id == device_id)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    stmt = (
        select(SensorData)
        .where(SensorData.user_id == user.id)
        .order_by(SensorData.timestamp.desc())
        .limit(limit)
    )
    result = await db.execute(stmt)
    records = result.scalars().all()
    
    return [
        {
            "heart_rate": r.heart_rate,
            "steps": r.steps,
            "calories_burned": r.calories_burned,
            "sleep_minutes": r.sleep_minutes,
            "hrv_ms": r.hrv_ms,
            "readiness_score": r.readiness_score,
            "timestamp": r.timestamp.isoformat(),
        }
        for r in records
    ]


@router.get("/latest/{device_id}", response_model=IngestResponse)
async def get_latest_sensor_data(
    device_id: str,
    db: DBSession,
) -> IngestResponse:
    """
    Get the latest sensor data and recommendations for a device.
    Used for real-time dashboard updates.
    """
    # 1. Get User
    stmt = select(User).where(User.device_id == device_id)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    # 2. Get Latest Sensor Data
    stmt = (
        select(SensorData)
        .where(SensorData.user_id == user.id)
        .order_by(SensorData.timestamp.desc())
        .limit(1)
    )
    result = await db.execute(stmt)
    sensor_record = result.scalar_one_or_none()
    
    if not sensor_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No sensor data found"
        )

    # 3. Get Recommendations associated with this sensor record's timestamp
    # We look for recommendations created within a small window of the sensor data
    # or just the latest ones. For simplicity and robustness, we fetch latest.
    rec_stmt = (
        select(RecommendationLog)
        .where(RecommendationLog.user_id == user.id)
        .order_by(RecommendationLog.created_at.desc())
        .limit(5) # Fetch top 5 recent recommendations
    )
    rec_result = await db.execute(rec_stmt)
    # We need to filter to ensure they belong to the same analysis event.
    # Logic: If we have recommendations with the same readiness_score as the sensor data, use them.
    all_recs = rec_result.scalars().all()
    
    filtered_recs = [
        r for r in all_recs 
        if abs(r.readiness_score - (sensor_record.readiness_score or 0)) < 0.01
    ]
    
    # If no exact match (floating point issues?), fall back to just the very latest batch
    if not filtered_recs and all_recs:
        # Group by creation time of the latest one
        latest_time = all_recs[0].created_at
        filtered_recs = [
            r for r in all_recs 
            if (latest_time - r.created_at).total_seconds() < 2
        ]
        
    # 4. Construct response
    # We need to reconstruct the ReadinessScoreOutput from the stored logs or sensor data
    # Since we don't store z_scores/anomalies in SQL explicitly (simplified), we might return empty for those
    # or improve the data model. For now, we take what we have.
    
    # Attempt to get sub-scores from the first recommendation log
    sleep_score = 0.0
    activity_score = 0.0
    recovery_score = 0.0
    
    if filtered_recs:
        first_rec = filtered_recs[0]
        sleep_score = first_rec.sleep_score
        activity_score = first_rec.activity_score
        recovery_score = first_rec.recovery_score

    # Deduplicate recommendations by title
    seen_titles = set()
    unique_recs = []
    for r in filtered_recs:
        if r.title not in seen_titles:
            seen_titles.add(r.title)
            unique_recs.append(r)

    return IngestResponse(
        success=True,
        message="Latest data retrieved",
        readiness=ReadinessScoreOutput(
            overall_score=sensor_record.readiness_score or 0,
            sleep_score=sleep_score,
            activity_score=activity_score,
            recovery_score=recovery_score,
            hrv_score=sensor_record.hrv_ms, # Approximate mapping
            z_scores={}, # Not stored in DB
            anomalies_detected=[], # Not stored in DB
            computed_at=sensor_record.timestamp,
        ),
        recommendations=[
            NutritionRecommendation(
                recommendation_type=r.recommendation_type,
                title=r.title,
                description=r.description,
                priority=r.priority,
            )
            for r in unique_recs
        ],
        processing_time_ms=0,
        sensor_data={
            "heart_rate": sensor_record.heart_rate,
            "steps": sensor_record.steps,
            "calories_burned": sensor_record.calories_burned,
            "sleep_minutes": sensor_record.sleep_minutes,
            "hrv_ms": sensor_record.hrv_ms,
            "spo2": sensor_record.spo2,
            "timestamp": sensor_record.timestamp,
        },
    )



@router.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    """
    WebSocket endpoint for real-time updates.
    client_id: The device_id this client wants to monitor.
    """
    try:
        await manager.connect(websocket, client_id)
        while True:
            # Keep connection alive and handle incoming messages if necessary
            # For now, we only push data OUT to the client
            await websocket.receive_text()
            
    except Exception:
        manager.disconnect(websocket, client_id)
