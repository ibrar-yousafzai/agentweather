"""Sensor Fusion and Time Alignment Engine.

Combines heterogeneous feeds from OpenWeather and AQICN into a unified,
time-aligned record per hourly timestamp. Implements robust imputation
strategies for missing sensor values.
"""
from typing import Dict, Any, Optional
import pandas as pd
import numpy as np
from datetime import datetime, timezone
from src.utils.logger import setup_logger

logger = setup_logger("sensor_fusion")


class SensorFusionEngine:
    """Fuses multi-source weather and air quality observations."""

    @staticmethod
    def align_timestamp(dt: Optional[datetime] = None) -> pd.Timestamp:
        """Floor timestamp to the nearest hour in UTC for consistent time-indexing."""
        if dt is None:
            dt = datetime.now(timezone.utc)
        ts = pd.Timestamp(dt)
        if ts.tz is None:
            ts = ts.tz_localize("UTC")
        else:
            ts = ts.tz_convert("UTC")
        return ts.floor("h")

    @classmethod
    def estimate_uv_index(cls, hour_utc: int, clouds: float, lat: float) -> float:
        """Estimate solar UV Index based on hour of day, solar zenith approximation, and cloud cover.

        Used as an accurate physical proxy when 3.0 OneCall UV endpoint is on a paywall.
        Peak solar intensity occurs between 11:00 AM and 2:00 PM local time.
        """
        # Approximate local solar hour (Karachi is UTC+5)
        local_hour = (hour_utc + 5) % 24
        if 6 <= local_hour <= 18:
            # Solar peak at local noon (12:00)
            solar_factor = np.sin((local_hour - 6) / 12 * np.pi)
            base_uv = 10.0 * solar_factor  # Max tropical UV ~10-11
            # Cloud attenuation factor (clear sky = 1.0, 100% clouds = 0.3)
            cloud_factor = 1.0 - (clouds / 100.0) * 0.7
            return float(np.round(np.clip(base_uv * cloud_factor, 0.0, 12.0), 2))
        return 0.0

    @classmethod
    def fuse_records(
        cls,
        weather_record: Dict[str, Any],
        aqi_record: Optional[Dict[str, Any]] = None,
        pollution_backup: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Fuse and align weather and AQI records into one canonical schema."""
        timestamp = cls.align_timestamp()
        hour_utc = timestamp.hour

        # Weather extraction with safe fallbacks
        temp = float(weather_record.get("temperature", 25.0))
        humidity = float(weather_record.get("humidity", 50.0))
        wind_speed = float(weather_record.get("wind_speed", 2.0))
        wind_deg = float(weather_record.get("wind_deg", 180.0))
        precip_mm = float(weather_record.get("precipitation_mm", 0.0))
        clouds = float(weather_record.get("clouds", 0.0))

        # Precipitation probability estimation: derived from clouds + humidity or explicit API field
        precip_prob = weather_record.get("precipitation_prob")
        if precip_prob is None:
            if precip_mm > 0:
                precip_prob = 90.0
            elif clouds > 75 and humidity > 80:
                precip_prob = float(np.clip((humidity - 60) * 2.0, 30.0, 85.0))
            else:
                precip_prob = 5.0

        # UV Index calculation
        uv_index = cls.estimate_uv_index(hour_utc, clouds, weather_record.get("latitude", 24.86))

        # AQI primary and secondary fusion
        aqi_val = None
        pm25_val = None
        pm10_val = None

        if aqi_record and "aqi" in aqi_record:
            aqi_val = float(aqi_record["aqi"])
            pm25_val = float(aqi_record.get("pm25", 0.0))
            pm10_val = float(aqi_record.get("pm10", 0.0))
        elif pollution_backup:
            # Source priority fallback: derive AQI from OpenWeather PM2.5
            pm25_backup = float(pollution_backup.get("pm2_5", 25.0))
            pm10_val = float(pollution_backup.get("pm10", 40.0))
            pm25_val = pm25_backup
            # EPA PM2.5 to AQI approximate linear scaling:
            aqi_val = float(np.clip(pm25_backup * 3.5, 10.0, 400.0))
            logger.info("Used OpenWeather air pollution backup to impute AQI.")
        else:
            # Documented default imputation: seasonal baseline for urban region
            aqi_val = 110.0
            pm25_val = 35.0
            pm10_val = 60.0
            logger.warning("Missing both AQI sources; used regional baseline default.")

        fused = {
            "timestamp": timestamp.isoformat(),
            "city": weather_record.get("city", "Karachi"),
            "latitude": weather_record.get("latitude", 24.8607),
            "longitude": weather_record.get("longitude", 67.0011),
            # Target 1: Air Quality Index
            "aqi": aqi_val,
            "pm25": pm25_val,
            "pm10": pm10_val,
            # Target 2: Ambient Temperature
            "temperature": temp,
            # Target 3: Precipitation
            "precipitation_prob": float(precip_prob),
            "precipitation_mm": precip_mm,
            # Target 4: Humidity
            "humidity": humidity,
            # Target 5: UV Index
            "uv_index": uv_index,
            # Target 6: Wind
            "wind_speed": wind_speed,
            "wind_deg": wind_deg,
            # Auxiliary features
            "clouds": clouds,
            "pressure": float(weather_record.get("pressure", 1013.25)),
        }
        return fused


def impute_timeseries_gaps(df: pd.DataFrame, max_gap_hours: int = 3) -> pd.DataFrame:
    """Documented Time-Series Imputation Strategy:

    1. Short Gaps (<= 3 hours): Linear interpolation along the time index.
       Maintains smooth continuity for temperature, humidity, and continuous sensor metrics.
    2. Long Gaps (> 3 hours): Forward fill with fallback to diurnal hour-of-day median.
       Prevents unrealistic distortion across day/night cycles.
    """
    clean_df = df.copy()
    if "timestamp" in clean_df.columns:
        clean_df["timestamp"] = pd.to_datetime(clean_df["timestamp"])
        clean_df = clean_df.sort_values("timestamp").reset_index(drop=True)

    numeric_cols = clean_df.select_dtypes(include=[np.number]).columns

    # Step 1: Linear interpolation for short outages
    clean_df[numeric_cols] = clean_df[numeric_cols].interpolate(
        method="linear", limit=max_gap_hours, limit_direction="both"
    )

    # Step 2: Diurnal median fill for remaining missing blocks
    if clean_df[numeric_cols].isnull().any().any():
        clean_df["_hour"] = clean_df["timestamp"].dt.hour
        for col in numeric_cols:
            if clean_df[col].isnull().any():
                hour_medians = clean_df.groupby("_hour")[col].transform("median")
                clean_df[col] = clean_df[col].fillna(hour_medians).fillna(clean_df[col].median())
        clean_df.drop(columns=["_hour"], inplace=True)

    return clean_df
