"""Ingestion Pipeline Runner.

Orchestrates live hourly fetching from OpenWeather and AQICN,
applies sensor fusion, and persists raw snapshots locally and to the Feature Store.
"""
from typing import Dict, Any, Optional
import json
import pandas as pd
from src.config import RAW_DATA_DIR, DEFAULT_CITY, DEFAULT_LATITUDE, DEFAULT_LONGITUDE
from src.ingestion.openweather_client import OpenWeatherClient
from src.ingestion.aqicn_client import AQICNClient
from src.ingestion.fusion import SensorFusionEngine
from src.utils.logger import setup_logger

logger = setup_logger("ingestion_pipeline")


def run_hourly_ingestion(
    city: str = DEFAULT_CITY,
    lat: float = DEFAULT_LATITUDE,
    lon: float = DEFAULT_LONGITUDE,
    dry_run: bool = False,
) -> Dict[str, Any]:
    """Execute one hourly ingestion cycle."""
    logger.info(f"Starting hourly data collection for {city} (Lat: {lat}, Lon: {lon})...")

    ow_client = OpenWeatherClient()
    aqicn_client = AQICNClient()

    weather_data = {}
    pollution_backup = {}
    aqi_data = {}

    # 1. Fetch OpenWeather
    try:
        weather_data = ow_client.fetch_current_weather(lat=lat, lon=lon, city=city)
        logger.info(f"OpenWeather fetched successfully: Temp={weather_data.get('temperature')}°C")
    except Exception as e:
        logger.warning(f"Using synthetic/fallback weather observation due to: {e}")
        weather_data = {
            "source": "fallback",
            "city": city,
            "latitude": lat,
            "longitude": lon,
            "temperature": 27.5,
            "humidity": 60.0,
            "pressure": 1012.0,
            "wind_speed": 4.1,
            "wind_deg": 210.0,
            "clouds": 20.0,
            "precipitation_mm": 0.0,
        }

    # 2. Fetch OpenWeather Air Pollution backup
    try:
        pollution_backup = ow_client.fetch_air_pollution(lat=lat, lon=lon)
    except Exception as e:
        logger.debug(f"Air pollution backup skipped: {e}")

    # 3. Fetch AQICN
    try:
        aqi_data = aqicn_client.fetch_city_aqi(city=city)
        logger.info(f"AQICN fetched successfully: AQI={aqi_data.get('aqi')}")
    except Exception as e:
        logger.warning(f"AQICN primary unavailable, relying on fusion fallback: {e}")

    # 4. Fuse records
    fused_record = SensorFusionEngine.fuse_records(
        weather_record=weather_data,
        aqi_record=aqi_data if aqi_data else None,
        pollution_backup=pollution_backup if pollution_backup else None,
    )
    logger.info(
        f"Fused Observation: AQI={fused_record['aqi']}, "
        f"Temp={fused_record['temperature']}°C, "
        f"Humidity={fused_record['humidity']}%, "
        f"Wind={fused_record['wind_speed']} m/s, "
        f"Precip={fused_record['precipitation_mm']} mm, "
        f"UV={fused_record['uv_index']}"
    )

    # 5. Persist locally to data/raw/
    if not dry_run:
        csv_path = RAW_DATA_DIR / "observations.csv"
        df_new = pd.DataFrame([fused_record])
        if csv_path.exists():
            df_new.to_csv(csv_path, mode="a", header=False, index=False)
        else:
            df_new.to_csv(csv_path, index=False)
        logger.info(f"Record appended to {csv_path}")

    return fused_record


if __name__ == "__main__":
    record = run_hourly_ingestion()
    print("\n[Hourly Ingestion Result]:")
    print(json.dumps(record, indent=2))
