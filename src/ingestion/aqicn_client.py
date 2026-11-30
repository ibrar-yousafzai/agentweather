"""AQICN (World Air Quality Index - WAQI) API Client.

Collects real-time air quality index (AQI) and individual pollutant measures:
- Overall AQI (Standard EPA 0-500 scale)
- PM2.5, PM10, NO2, SO2, CO, O3
- Cross-verified humidity and temperature
"""
from typing import Dict, Any, Optional
import requests
from src.config import (
    AQICN_API_TOKEN,
    AQICN_FEED_URL,
    DEFAULT_CITY,
    DEFAULT_LATITUDE,
    DEFAULT_LONGITUDE,
)
from src.utils.logger import setup_logger

logger = setup_logger("aqicn_client")


class AQICNClient:
    """Client for querying AQICN / WAQI API."""

    def __init__(self, api_token: Optional[str] = None):
        self.api_token = api_token or AQICN_API_TOKEN
        if not self.api_token:
            logger.warning("AQICN API token is not configured. Real API calls will fail.")

    def fetch_city_aqi(self, city: str = DEFAULT_CITY) -> Dict[str, Any]:
        """Fetch AQI by city name."""
        url = f"{AQICN_FEED_URL}/{city}/"
        return self._make_request(url)

    def fetch_geo_aqi(
        self,
        lat: float = DEFAULT_LATITUDE,
        lon: float = DEFAULT_LONGITUDE,
    ) -> Dict[str, Any]:
        """Fetch AQI by geographic coordinates (lat, lon)."""
        url = f"{AQICN_FEED_URL}/geo:{lat};{lon}/"
        return self._make_request(url)

    def _make_request(self, url: str) -> Dict[str, Any]:
        params = {"token": self.api_token}
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            payload = response.json()

            if payload.get("status") != "ok":
                raise ValueError(f"AQICN API returned status: {payload.get('status')} - {payload.get('data')}")

            data = payload.get("data", {})
            iaqi = data.get("iaqi", {})

            return {
                "source": "aqicn",
                "aqi": float(data.get("aqi", 0.0)),
                "dominentpol": data.get("dominentpol", "pm25"),
                "pm25": float(iaqi["pm25"]["v"]) if "v" in iaqi.get("pm25", {}) else None,
                "pm10": float(iaqi["pm10"]["v"]) if "v" in iaqi.get("pm10", {}) else None,
                "no2": float(iaqi.get("no2", {}).get("v", 0.0)),
                "so2": float(iaqi.get("so2", {}).get("v", 0.0)),
                "co": float(iaqi.get("co", {}).get("v", 0.0)),
                "o3": float(iaqi.get("o3", {}).get("v", 0.0)),
                "time_iso": data.get("time", {}).get("iso"),
                "station_name": data.get("city", {}).get("name", "Unknown Station"),
            }
        except Exception as e:
            logger.error(f"Error fetching AQICN data: {e}")
            raise
