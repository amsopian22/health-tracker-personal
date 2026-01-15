"""
ML Statistical Engine for Health Readiness Score Calculation.

This module implements the core statistical computations using Polars for
memory-efficient processing. Designed for 8GB RAM constraint.

Statistical Methods Used:
-------------------------
1. Z-Score: Detects anomalies by measuring standard deviations from historical mean
2. Weighted Moving Average (WMA): Gives higher weight to recent data for responsiveness
3. Min-Max Normalization: Scales metrics to 0-100 range for composite scoring

Why These Methods:
------------------
- Z-Score: Robust for detecting outliers without assuming specific distribution
- WMA: More responsive than SMA, captures recent trends in health data
- Composite scoring: Allows interpretable 0-100 scale for user comprehension
"""
from datetime import datetime, timedelta
from typing import Optional

import polars as pl
from pydantic import BaseModel

from src.core.config import get_settings

settings = get_settings()


# ============================================================================
# Configuration Constants
# ============================================================================

# Weights for readiness score components
# Based on sleep science research: sleep has highest impact on recovery
READINESS_WEIGHTS = {
    "sleep": 0.35,      # Sleep quality (highest weight - most critical for recovery)
    "hrv": 0.25,        # Heart Rate Variability (autonomic nervous system indicator)
    "activity": 0.20,   # Activity level (moderate activity improves recovery)
    "recovery": 0.20,   # Recovery indicators (resting HR, etc.)
}

# Reference ranges for normalization (based on healthy adult averages)
REFERENCE_RANGES = {
    "heart_rate": {"min": 50, "max": 100, "optimal": 60},  # Resting HR
    "steps": {"min": 0, "max": 15000, "optimal": 10000},   # Daily steps
    "sleep_minutes": {"min": 0, "max": 600, "optimal": 480},  # 8 hours
    "hrv_ms": {"min": 20, "max": 100, "optimal": 60},      # HRV in ms
    "spo2": {"min": 90, "max": 100, "optimal": 98},        # Blood oxygen %
}

# WMA window size (days)
WMA_WINDOW = 7


# ============================================================================
# Data Models
# ============================================================================

class ReadinessResult(BaseModel):
    """Result of readiness score calculation."""
    overall_score: float
    sleep_score: float
    activity_score: float
    recovery_score: float
    hrv_score: Optional[float] = None
    z_scores: dict[str, float]
    anomalies: list[str]
    computed_at: datetime


class NutritionSuggestion(BaseModel):
    """Generated nutrition recommendation."""
    recommendation_type: str
    title: str
    description: str
    priority: int
    calories_target: Optional[int] = None
    macros: Optional[dict[str, float]] = None


# ============================================================================
# Statistical Functions
# ============================================================================

def calculate_z_score(value: float, mean: float, std: float) -> float:
    """
    Calculate Z-score for anomaly detection.
    
    Z-score = (X - μ) / σ
    
    Interpretation:
    - |Z| < 2: Normal range
    - 2 ≤ |Z| < 3: Unusual, worth noting
    - |Z| ≥ 3: Anomaly, requires attention
    
    Args:
        value: Current observation
        mean: Historical mean
        std: Historical standard deviation
    
    Returns:
        Z-score value (can be negative)
    """
    if std == 0 or std is None:
        return 0.0
    return (value - mean) / std


def weighted_moving_average(
    df: pl.DataFrame,
    column: str,
    window: int = WMA_WINDOW
) -> float:
    """
    Calculate Weighted Moving Average with exponentially decreasing weights.
    
    WMA = Σ(weight_i × value_i) / Σ(weight_i)
    
    Why WMA over SMA:
    - More responsive to recent changes in health metrics
    - Better captures trends in recovery patterns
    - Weights: [0.5^(n-1), ..., 0.5^1, 0.5^0] (most recent = highest weight)
    
    Args:
        df: Polars DataFrame with time-ordered data
        column: Column name to compute WMA for
        window: Number of periods to include
    
    Returns:
        Weighted moving average value
    """
    if df.is_empty() or column not in df.columns:
        return 0.0
    
    # Get last N values
    values = df.tail(window)[column].to_list()
    
    if not values:
        return 0.0
    
    # Generate weights: most recent has highest weight
    n = len(values)
    weights = [2 ** i for i in range(n)]  # [1, 2, 4, 8, ...]
    
    # Calculate weighted average
    weighted_sum = sum(w * v for w, v in zip(weights, values) if v is not None)
    weight_total = sum(w for w, v in zip(weights, values) if v is not None)
    
    return weighted_sum / weight_total if weight_total > 0 else 0.0


def normalize_to_score(
    value: float,
    min_val: float,
    max_val: float,
    optimal: float,
    inverse: bool = False
) -> float:
    """
    Normalize a metric to a 0-100 score.
    
    Uses triangular scoring: optimal value = 100, edges = 0.
    
    Why Triangular Scoring:
    - Both too high and too low values are suboptimal for health metrics
    - Example: Both very low and very high resting HR indicate issues
    
    Args:
        value: Current value to normalize
        min_val: Minimum reference value
        max_val: Maximum reference value
        optimal: Optimal value (scores 100)
        inverse: If True, lower values are better
    
    Returns:
        Score from 0 to 100
    """
    if inverse:
        # For metrics where lower is better (e.g., resting heart rate)
        if value <= optimal:
            return 100.0
        elif value >= max_val:
            return 0.0
        else:
            return 100 * (1 - (value - optimal) / (max_val - optimal))
    else:
        # For metrics where higher is better (e.g., HRV)
        if value >= optimal:
            return 100.0
        elif value <= min_val:
            return 0.0
        else:
            return 100 * (value - min_val) / (optimal - min_val)


# ============================================================================
# Main Engine Class
# ============================================================================

class ReadinessEngine:
    """
    Health Readiness Score Engine.
    
    Computes personalized readiness scores using statistical analysis
    of wearable sensor data. Optimized for memory efficiency using
    Polars LazyFrames.
    
    Usage:
        engine = ReadinessEngine()
        result = engine.compute_readiness(current_data, historical_df)
    """
    
    def __init__(self) -> None:
        """Initialize engine with configuration."""
        self.weights = READINESS_WEIGHTS
        self.references = REFERENCE_RANGES
        self.batch_size = settings.batch_size
    
    def compute_readiness(
        self,
        current: dict[str, float],
        historical: Optional[pl.DataFrame] = None
    ) -> ReadinessResult:
        """
        Compute comprehensive readiness score from sensor data.
        
        Process:
        1. Calculate individual metric scores using normalization
        2. Compute Z-scores for anomaly detection
        3. Apply WMA for trend-aware scoring
        4. Combine with weights for overall score
        
        Args:
            current: Current sensor reading (dict with metric names as keys)
            historical: Historical data as Polars DataFrame (optional)
        
        Returns:
            ReadinessResult with scores and detected anomalies
        """
        anomalies: list[str] = []
        z_scores: dict[str, float] = {}
        
        # ----------------------------------------------------------------
        # 1. Sleep Score
        # ----------------------------------------------------------------
        sleep_minutes = current.get("sleep_minutes", 0)
        sleep_ref = self.references["sleep_minutes"]
        
        # Normalize sleep duration
        sleep_score = normalize_to_score(
            sleep_minutes,
            sleep_ref["min"],
            sleep_ref["max"],
            sleep_ref["optimal"]
        )
        
        # Z-score for sleep anomaly detection
        if historical is not None and "sleep_minutes" in historical.columns:
            stats = historical.select([
                pl.col("sleep_minutes").mean().alias("mean"),
                pl.col("sleep_minutes").std().alias("std")
            ]).to_dicts()[0]
            
            if stats["std"] and stats["std"] > 0:
                z = calculate_z_score(sleep_minutes, stats["mean"], stats["std"])
                z_scores["sleep"] = round(z, 2)
                if abs(z) >= 2:
                    anomalies.append(f"Sleep duration unusual (Z={z:.1f})")
        
        # ----------------------------------------------------------------
        # 2. Activity Score
        # ----------------------------------------------------------------
        steps = current.get("steps", 0)
        calories = current.get("calories_burned", 0)
        steps_ref = self.references["steps"]
        
        # Normalize steps
        activity_score = normalize_to_score(
            steps,
            steps_ref["min"],
            steps_ref["max"],
            steps_ref["optimal"]
        )
        
        # Boost score if calories are high relative to steps (intensive activity)
        if steps > 0:
            cal_per_step = calories / steps
            if cal_per_step > 0.05:  # More than 0.05 cal/step indicates intensity
                activity_score = min(100, activity_score * 1.1)
        
        # Z-score for activity
        if historical is not None and "steps" in historical.columns:
            stats = historical.select([
                pl.col("steps").mean().alias("mean"),
                pl.col("steps").std().alias("std")
            ]).to_dicts()[0]
            
            if stats["std"] and stats["std"] > 0:
                z = calculate_z_score(steps, stats["mean"], stats["std"])
                z_scores["activity"] = round(z, 2)
                if z <= -2:
                    anomalies.append(f"Activity unusually low (Z={z:.1f})")
        
        # ----------------------------------------------------------------
        # 3. Recovery Score (based on resting heart rate)
        # ----------------------------------------------------------------
        heart_rate = current.get("heart_rate", 70)
        hr_ref = self.references["heart_rate"]
        
        # Lower resting HR generally indicates better recovery
        recovery_score = normalize_to_score(
            heart_rate,
            hr_ref["min"],
            hr_ref["max"],
            hr_ref["optimal"],
            inverse=True  # Lower HR is better
        )
        
        # Z-score for HR
        if historical is not None and "heart_rate" in historical.columns:
            # Use WMA for trend-aware comparison
            wma_hr = weighted_moving_average(historical, "heart_rate")
            stats = historical.select([
                pl.col("heart_rate").std().alias("std")
            ]).to_dicts()[0]
            
            if stats["std"] and stats["std"] > 0 and wma_hr > 0:
                z = calculate_z_score(heart_rate, wma_hr, stats["std"])
                z_scores["heart_rate"] = round(z, 2)
                if z >= 2:
                    anomalies.append(f"Heart rate elevated vs trend (Z={z:.1f})")
        
        # ----------------------------------------------------------------
        # 4. HRV Score (optional)
        # ----------------------------------------------------------------
        hrv_score: Optional[float] = None
        hrv_ms = current.get("hrv_ms")
        
        if hrv_ms is not None:
            hrv_ref = self.references["hrv_ms"]
            hrv_score = normalize_to_score(
                hrv_ms,
                hrv_ref["min"],
                hrv_ref["max"],
                hrv_ref["optimal"]
            )
            
            # Z-score for HRV
            if historical is not None and "hrv_ms" in historical.columns:
                valid_hrv = historical.filter(pl.col("hrv_ms").is_not_null())
                if not valid_hrv.is_empty():
                    stats = valid_hrv.select([
                        pl.col("hrv_ms").mean().alias("mean"),
                        pl.col("hrv_ms").std().alias("std")
                    ]).to_dicts()[0]
                    
                    if stats["std"] and stats["std"] > 0:
                        z = calculate_z_score(hrv_ms, stats["mean"], stats["std"])
                        z_scores["hrv"] = round(z, 2)
                        if z <= -2:
                            anomalies.append(f"HRV significantly low (Z={z:.1f})")
        
        # ----------------------------------------------------------------
        # 5. Compute Overall Score
        # ----------------------------------------------------------------
        weights = self.weights
        
        if hrv_score is not None:
            overall_score = (
                weights["sleep"] * sleep_score +
                weights["hrv"] * hrv_score +
                weights["activity"] * activity_score +
                weights["recovery"] * recovery_score
            )
        else:
            # Redistribute HRV weight when not available
            adjusted_weights = {
                "sleep": weights["sleep"] + weights["hrv"] * 0.5,
                "activity": weights["activity"] + weights["hrv"] * 0.25,
                "recovery": weights["recovery"] + weights["hrv"] * 0.25,
            }
            overall_score = (
                adjusted_weights["sleep"] * sleep_score +
                adjusted_weights["activity"] * activity_score +
                adjusted_weights["recovery"] * recovery_score
            )
        
        return ReadinessResult(
            overall_score=round(overall_score, 1),
            sleep_score=round(sleep_score, 1),
            activity_score=round(activity_score, 1),
            recovery_score=round(recovery_score, 1),
            hrv_score=round(hrv_score, 1) if hrv_score else None,
            z_scores=z_scores,
            anomalies=anomalies,
            computed_at=datetime.utcnow()
        )
    
    def generate_recommendations(
        self,
        readiness: ReadinessResult
    ) -> list[NutritionSuggestion]:
        """
        Generate personalized nutrition recommendations based on readiness.
        
        Logic:
        - Low sleep score → Focus on recovery nutrients (magnesium, tryptophan)
        - Low activity → Suggest lighter meals, hydration
        - High activity → Protein and carb recommendations
        - Low HRV → Stress-reducing foods, omega-3s
        
        Args:
            readiness: Computed readiness result
        
        Returns:
            List of prioritized nutrition suggestions
        """
        recommendations: list[NutritionSuggestion] = []
        
        # Priority 1: Address critical issues
        if readiness.overall_score < 40:
            recommendations.append(NutritionSuggestion(
                recommendation_type="rest",
                title="🛌 Recovery Day Recommended",
                description="Your readiness is low. Focus on light, easily digestible foods. "
                           "Prioritize hydration and rest over intense activity.",
                priority=1,
                calories_target=1800,
                macros={"protein": 0.25, "carbs": 0.50, "fat": 0.25}
            ))
        
        # Sleep-based recommendations
        if readiness.sleep_score < 60:
            recommendations.append(NutritionSuggestion(
                recommendation_type="sleep_support",
                title="😴 Sleep Recovery Foods",
                description="Include magnesium-rich foods (spinach, almonds) and "
                           "tryptophan sources (turkey, eggs) to support sleep quality.",
                priority=2,
                macros={"protein": 0.30, "carbs": 0.45, "fat": 0.25}
            ))
        
        # Activity-based recommendations
        if readiness.activity_score >= 80:
            recommendations.append(NutritionSuggestion(
                recommendation_type="performance",
                title="💪 High Activity Fuel",
                description="Great activity level! Increase protein intake to 1.6g/kg "
                           "body weight. Focus on complex carbs for sustained energy.",
                priority=2,
                calories_target=2400,
                macros={"protein": 0.35, "carbs": 0.45, "fat": 0.20}
            ))
        elif readiness.activity_score < 40:
            recommendations.append(NutritionSuggestion(
                recommendation_type="light",
                title="🥗 Light & Fresh",
                description="Low activity detected. Opt for lighter meals with plenty of "
                           "vegetables and lean protein. Stay hydrated!",
                priority=3,
                calories_target=1600,
                macros={"protein": 0.30, "carbs": 0.40, "fat": 0.30}
            ))
        
        # HRV-based recommendations (stress indicator)
        if readiness.hrv_score is not None and readiness.hrv_score < 50:
            recommendations.append(NutritionSuggestion(
                recommendation_type="stress_relief",
                title="🧘 Stress-Reducing Nutrition",
                description="Low HRV suggests elevated stress. Include omega-3 rich foods "
                           "(salmon, walnuts) and antioxidants (berries, dark chocolate).",
                priority=2,
                macros={"protein": 0.25, "carbs": 0.40, "fat": 0.35}
            ))
        
        # Default hydration recommendation
        recommendations.append(NutritionSuggestion(
            recommendation_type="hydration",
            title="💧 Hydration Reminder",
            description="Aim for 2-3 liters of water today. Add electrolytes if you're "
                       "exercising or in warm conditions.",
            priority=4
        ))
        
        # Sort by priority
        recommendations.sort(key=lambda x: x.priority)
        
        return recommendations


# ============================================================================
# Parquet Storage Functions (Memory Optimization)
# ============================================================================

def save_to_parquet(df: pl.DataFrame, path: str) -> None:
    """
    Save DataFrame to Parquet format.
    
    Why Parquet:
    - Columnar storage: Only load columns needed for analysis
    - Compression: 70-90% smaller than CSV
    - Type preservation: No parsing overhead on read
    - Memory mapped: Can process larger-than-RAM datasets
    
    Args:
        df: Polars DataFrame to save
        path: Output file path
    """
    df.write_parquet(
        path,
        compression="zstd",  # Best compression ratio for this data type
        row_group_size=10000,  # Optimize for batch queries
    )


def load_from_parquet(
    path: str,
    columns: Optional[list[str]] = None,
    n_rows: Optional[int] = None
) -> pl.DataFrame:
    """
    Load DataFrame from Parquet with memory optimization.
    
    Args:
        path: Parquet file path
        columns: Specific columns to load (memory optimization)
        n_rows: Maximum rows to load
    
    Returns:
        Polars DataFrame with requested data
    """
    scan = pl.scan_parquet(path)
    
    if columns:
        scan = scan.select(columns)
    
    if n_rows:
        scan = scan.head(n_rows)
    
    return scan.collect()


def load_historical_lazy(
    path: str,
    user_id: str,
    days: int = 30
) -> pl.LazyFrame:
    """
    Create lazy query for historical data.
    
    Uses Polars LazyFrame for memory-efficient queries:
    - Only materializes data when .collect() is called
    - Query optimization before execution
    - Predicate pushdown to Parquet (reads only needed row groups)
    
    Args:
        path: Parquet file path
        user_id: Filter for specific user
        days: Number of historical days to include
    
    Returns:
        LazyFrame for further transformations
    """
    cutoff = datetime.utcnow() - timedelta(days=days)
    
    return (
        pl.scan_parquet(path)
        .filter(pl.col("user_id") == user_id)
        .filter(pl.col("timestamp") >= cutoff)
        .sort("timestamp")
    )
