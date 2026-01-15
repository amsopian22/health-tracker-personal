"""
Tests for ML Engine statistical functions.
"""
import polars as pl
import pytest

from src.ml_logic.engine import (
    ReadinessEngine,
    calculate_z_score,
    normalize_to_score,
    weighted_moving_average,
)


class TestZScore:
    """Test Z-score calculation."""
    
    def test_z_score_normal(self):
        """Test Z-score with normal values."""
        z = calculate_z_score(100, 100, 10)
        assert z == 0.0
    
    def test_z_score_positive(self):
        """Test Z-score above mean."""
        z = calculate_z_score(120, 100, 10)
        assert z == 2.0
    
    def test_z_score_negative(self):
        """Test Z-score below mean."""
        z = calculate_z_score(80, 100, 10)
        assert z == -2.0
    
    def test_z_score_zero_std(self):
        """Test Z-score with zero std returns 0."""
        z = calculate_z_score(100, 100, 0)
        assert z == 0.0


class TestNormalization:
    """Test normalization function."""
    
    def test_optimal_value_scores_100(self):
        """Optimal value should score 100."""
        score = normalize_to_score(480, 0, 600, 480)
        assert score == 100.0
    
    def test_min_value_scores_0(self):
        """Minimum value should score 0."""
        score = normalize_to_score(0, 0, 600, 480)
        assert score == 0.0
    
    def test_inverse_scoring(self):
        """Test inverse scoring (lower is better)."""
        # Lower heart rate is better
        score = normalize_to_score(60, 50, 100, 60, inverse=True)
        assert score == 100.0
        
        # High HR scores lower
        score = normalize_to_score(100, 50, 100, 60, inverse=True)
        assert score == 0.0


class TestWeightedMovingAverage:
    """Test WMA calculation."""
    
    def test_wma_basic(self):
        """Test basic WMA calculation."""
        df = pl.DataFrame({
            "heart_rate": [70, 72, 74, 76, 78]
        })
        wma = weighted_moving_average(df, "heart_rate", window=5)
        # Most recent values should have higher weight
        assert wma > 74  # Should be weighted toward recent higher values
    
    def test_wma_empty_df(self):
        """Test WMA with empty DataFrame."""
        df = pl.DataFrame({"heart_rate": []})
        wma = weighted_moving_average(df, "heart_rate")
        assert wma == 0.0


class TestReadinessEngine:
    """Test ReadinessEngine class."""
    
    def test_compute_readiness_basic(self):
        """Test basic readiness computation."""
        engine = ReadinessEngine()
        current = {
            "heart_rate": 65,
            "steps": 8000,
            "calories_burned": 400,
            "sleep_minutes": 450,
            "hrv_ms": 55,
        }
        result = engine.compute_readiness(current)
        
        assert 0 <= result.overall_score <= 100
        assert 0 <= result.sleep_score <= 100
        assert 0 <= result.activity_score <= 100
        assert 0 <= result.recovery_score <= 100
    
    def test_generate_recommendations(self):
        """Test recommendation generation."""
        engine = ReadinessEngine()
        current = {
            "heart_rate": 75,
            "steps": 3000,
            "calories_burned": 150,
            "sleep_minutes": 300,  # Low sleep
        }
        result = engine.compute_readiness(current)
        recommendations = engine.generate_recommendations(result)
        
        assert len(recommendations) > 0
        # Should recommend sleep support for low sleep
        types = [r.recommendation_type for r in recommendations]
        assert "sleep_support" in types or "hydration" in types
