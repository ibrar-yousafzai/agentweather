import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timezone
from src.ingestion.fusion import SensorFusionEngine, impute_timeseries_gaps


def test_align_timestamp_floors_to_hour():
    dt = datetime(2026, 11, 23, 14, 37, 45, tzinfo=timezone.utc)
    aligned = SensorFusionEngine.align_timestamp(dt)
    assert aligned.minute == 0
    assert aligned.second == 0
    assert aligned.hour == 14


def test_fuse_records_structure():
    weather = {
        "city": "Karachi",
        "latitude": 24.86,
        "longitude": 67.00,
        "temperature": 29.5,
        "humidity": 65.0,
        "wind_speed": 4.5,
        "wind_deg": 240.0,
        "precipitation_mm": 0.0,
        "clouds": 15.0,
        "pressure": 1012.0,
    }
    aqi = {
        "aqi": 115.0,
        "pm25": 42.0,
        "pm10": 78.0,
    }
    fused = SensorFusionEngine.fuse_records(weather, aqi)

    assert fused["city"] == "Karachi"
    assert fused["temperature"] == 29.5
    assert fused["aqi"] == 115.0
    assert "uv_index" in fused
    assert "precipitation_prob" in fused
    assert "wind_speed" in fused


def test_impute_timeseries_gaps():
    timestamps = pd.date_range("2026-11-20 00:00:00", periods=10, freq="1h")
    temps = [20.0, 21.0, np.nan, 23.0, np.nan, np.nan, np.nan, 27.0, 28.0, 29.0]
    df = pd.DataFrame({"timestamp": timestamps, "temperature": temps})

    imputed = impute_timeseries_gaps(df, max_gap_hours=2)
    # Check that short gap was filled with linear interpolation
    assert not np.isnan(imputed.loc[2, "temperature"])
    assert imputed.loc[2, "temperature"] == pytest.approx(22.0)
    # Check that no NaNs remain anywhere
    assert imputed["temperature"].isnull().sum() == 0
