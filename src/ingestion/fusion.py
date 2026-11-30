"""Sensor Fusion and Time Alignment Engine.

Combines feeds from OpenWeather, AQICN and Open-Meteo into one time-aligned
record per hourly timestamp.

Fusion rule (source priority, first available value wins):
  temperature / humidity / precip_mm : OpenWeather -> Open-Meteo
  UV index / rain probability        : Open-Meteo  -> API field / estimate
  AQI                                : AQICN -> OpenWeather PM2.5 estimate
Anything still unknown stays NaN and is filled later by impute_timeseries_gaps.
"""
from typing import Dict, Any, Optional
import pandas as pd
import numpy as np
from datetime import datetime, timezone
from src.utils.logger import setup_logger

logger = setup_logger("sensor_fusion")


def _first(*values) -> float:
    """Return the first value that is not None/NaN as float, else NaN."""
    for v in values:
        if v is not None:
            try:
                f = float(v)
            except (TypeError, ValueError):
                continue
            if not np.isnan(f):
                return f
    return np.nan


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
        """Fallback UV estimate from hour of day and cloud cover.

        Only used when Open-Meteo is unavailable.
        """
        local_hour = (hour_utc + 5) % 24  # Karachi is UTC+5
        if 6 <= local_hour <= 18:
            solar_factor = np.sin((local_hour - 6) / 12 * np.pi)
            base_uv = 10.0 * solar_factor
            cloud_factor = 1.0 - (clouds / 100.0) * 0.7
            return float(np.round(np.clip(base_uv * cloud_factor, 0.0, 12.0), 2))
        return 0.0

    @classmethod
    def fuse_records(
        cls,
        weather_record: Dict[str, Any],
        aqi_record: Optional[Dict[str, Any]] = None,
        pollution_backup: Optional[Dict[str, Any]] = None,
        open_meteo_record: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Fuse and align all source records into one canonical schema."""
        timestamp = cls.align_timestamp()
        hour_utc = timestamp.hour

        w = weather_record or {}
        om = open_meteo_record or {}

        # Weather: OpenWeather first, Open-Meteo as backup, else NaN (no fake defaults)
        temp = _first(w.get("temperature"), om.get("temperature"))
        humidity = _first(w.get("humidity"), om.get("humidity"))
        wind_speed = _first(w.get("wind_speed"))
        wind_deg = _first(w.get("wind_deg"))
        precip_mm = _first(w.get("precipitation_mm"), om.get("precipitation_mm"))
        clouds = _first(w.get("clouds"))
        pressure = _first(w.get("pressure"))

        # Rain probability: Open-Meteo -> API field -> rule of thumb
        precip_prob = _first(om.get("precipitation_prob"), w.get("precipitation_prob"))
        if np.isnan(precip_prob):
            if precip_mm > 0:
                precip_prob = 90.0
            elif clouds > 75 and humidity > 80:
                precip_prob = float(np.clip((humidity - 60) * 2.0, 30.0, 85.0))
            else:
                precip_prob = 5.0

        # UV index: Open-Meteo -> formula estimate
        uv_index = _first(om.get("uv_index"))
        if np.isnan(uv_index):
            safe_clouds = 0.0 if np.isnan(clouds) else clouds
            uv_index = cls.estimate_uv_index(
                hour_utc, safe_clouds, w.get("latitude", 24.86)
            )

        # AQI: AQICN first, OpenWeather PM2.5 estimate second, else NaN
        aqi_val = np.nan
        pm25_val = np.nan
        pm10_val = np.nan

        if aqi_record and aqi_record.get("aqi") is not None:
            aqi_val = float(aqi_record["aqi"])
            pm25_val = _first(aqi_record.get("pm25"))
            pm10_val = _first(aqi_record.get("pm10"))
        elif pollution_backup:
            pm25_val = _first(pollution_backup.get("pm2_5"))
            pm10_val = _first(pollution_backup.get("pm10"))
            if not np.isnan(pm25_val):
                aqi_val = float(np.clip(pm25_val * 3.5, 10.0, 400.0))
                logger.info("Used OpenWeather air pollution backup to estimate AQI.")

        if np.isnan(aqi_val):
            logger.warning("Both AQI sources missing; AQI left as NaN for imputation.")

        return {
            "timestamp": timestamp.isoformat(),
            "city": w.get("city", "Karachi"),
            "latitude": w.get("latitude", 24.8607),
            "longitude": w.get("longitude", 67.0011),
            "aqi": aqi_val,
            "pm25": pm25_val,
            "pm10": pm10_val,
            "temperature": temp,
            "precipitation_prob": float(precip_prob),
            "precipitation_mm": precip_mm,
            "humidity": humidity,
            "uv_index": float(uv_index),
            "wind_speed": wind_speed,
            "wind_deg": wind_deg,
            "clouds": clouds,
            "pressure": pressure,
        }


def impute_timeseries_gaps(df: pd.DataFrame, max_gap_hours: int = 3) -> pd.DataFrame:
    """Documented Time-Series Imputation Strategy:

    1. Short gaps (<= 3 hours): linear interpolation along the time index.
       Keeps temperature, humidity and other smooth metrics continuous.
    2. Longer gaps: median of the same hour of day (diurnal median), so a
       missing 3 AM value gets a typical 3 AM value, not an afternoon one.
    3. Last resort: the overall column median.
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