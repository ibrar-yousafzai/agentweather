"""OpenWeather API Client.

Collects real-time meteorological metrics:
- Temperature (°C)
- Humidity (%)
- Wind speed (m/s) and Wind direction (deg)
- Precipitation (mm volume & probability)
- UV Index & Air Pollution
"""
from typing import Dict, Any, Optional
import requests
from src.config import (
    OPENWEATHER_API_KEY,
    OPENWEATHER_CURRENT_URL,
    OPENWEATHER_FORECAST_URL,
    OPENWEATHER_AIR_POLLUTION_URL,
    DEFAULT_CITY,
    DEFAULT_LATITUDE,
    DEFAULT_LONGITUDE,
)
from src.utils.logger import setup_logger

logger = setup_logger("openweather_client")


class OpenWeatherClient:
    """Client for querying OpenWeather API endpoints."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or OPENWEATHER_API_KEY
        if not self.api_key:
            logger.warning("OpenWeather API key is not configured. Real API calls will fail.")

    def fetch_current_weather(
        self,
        lat: float = DEFAULT_LATITUDE,
        lon: float = DEFAULT_LONGITUDE,
        city: str = DEFAULT_CITY,
    ) -> Dict[str, Any]:
        """Fetch current weather metrics.

        Returns normalized dictionary with:
        temperature, humidity, wind_speed, wind_deg, precipitation_mm, timestamp.
        """
        params = {
            "lat": lat,
            "lon": lon,
            "appid": self.api_key,
            "units": "metric",
        }
        try:
            response = requests.get(OPENWEATHER_CURRENT_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            # Extract precipitation (OpenWeather reports rain.1h if rain occurred)
            rain_data = data.get("rain", {})
            precip_mm = rain_data.get("1h", 0.0) if isinstance(rain_data, dict) else 0.0

            return {
                "source": "openweather",
                "city": city,
                "latitude": lat,
                "longitude": lon,
                "timestamp_utc": data.get("dt"),
                "temperature": float(data.get("main", {}).get("temp", 0.0)),
                "feels_like": float(data.get("main", {}).get("feels_like", 0.0)),
                "humidity": float(data.get("main", {}).get("humidity", 0.0)),
                "pressure": float(data.get("main", {}).get("pressure", 1013.25)),
                "wind_speed": float(data.get("wind", {}).get("speed", 0.0)),
                "wind_deg": float(data.get("wind", {}).get("deg", 0.0)),
                "clouds": float(data.get("clouds", {}).get("all", 0.0)),
                "precipitation_mm": float(precip_mm),
                "weather_main": data.get("weather", [{}])[0].get("main", "Clear"),
                "weather_description": data.get("weather", [{}])[0].get("description", "clear sky"),
            }
        except Exception as e:
            logger.error(f"Error fetching OpenWeather data: {e}")
            raise

    def fetch_air_pollution(
        self,
        lat: float = DEFAULT_LATITUDE,
        lon: float = DEFAULT_LONGITUDE,
    ) -> Dict[str, Any]:
        """Fetch air pollution estimates from OpenWeather as a secondary/backup source."""
        params = {
            "lat": lat,
            "lon": lon,
            "appid": self.api_key,
        }
        try:
            response = requests.get(OPENWEATHER_AIR_POLLUTION_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            list_data = data.get("list", [{}])[0]
            components = list_data.get("components", {})
            return {
                "ow_aqi_scale": list_data.get("main", {}).get("aqi", 1),  # 1 (Good) to 5 (Very Poor)
                "pm2_5": components.get("pm2_5", 0.0),
                "pm10": components.get("pm10", 0.0),
                "no2": components.get("no2", 0.0),
                "o3": components.get("o3", 0.0),
                "so2": components.get("so2", 0.0),
                "co": components.get("co", 0.0),
            }
        except Exception as e:
            logger.warning(f"Could not fetch OpenWeather air pollution: {e}")
            return {}
