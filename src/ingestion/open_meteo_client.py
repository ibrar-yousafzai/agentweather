"""Open-Meteo client: free, no API key.
Provides modelled UV index, rain probability, humidity and temperature
for the current UTC hour."""
import logging
from datetime import datetime, timezone
from typing import Any, Dict, Optional

import requests

from src.config import DEFAULT_LATITUDE, DEFAULT_LONGITUDE

logger = logging.getLogger("open_meteo_client")

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


class OpenMeteoClient:
    def __init__(self, lat: float = DEFAULT_LATITUDE,
                 lon: float = DEFAULT_LONGITUDE, timeout: int = 15):
        self.lat = lat
        self.lon = lon
        self.timeout = timeout

    def fetch_current(self) -> Optional[Dict[str, Any]]:
        """Return values for the current UTC hour, or None if the call fails."""
        params = {
            "latitude": self.lat,
            "longitude": self.lon,
            "hourly": "uv_index,precipitation_probability,precipitation,"
                      "relative_humidity_2m,temperature_2m",
            "forecast_days": 1,
            "timezone": "UTC",
        }
        try:
            r = requests.get(FORECAST_URL, params=params, timeout=self.timeout)
            r.raise_for_status()
            hourly = r.json()["hourly"]
            now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:00")
            i = hourly["time"].index(now)
            return {
                "uv_index": hourly["uv_index"][i],
                "precipitation_prob": hourly["precipitation_probability"][i],
                "precipitation_mm": hourly["precipitation"][i],
                "humidity": hourly["relative_humidity_2m"][i],
                "temperature": hourly["temperature_2m"][i],
            }
        except Exception as e:
            logger.warning(f"Open-Meteo fetch failed: {e}")
            return None


if __name__ == "__main__":
    print(OpenMeteoClient().fetch_current())
    