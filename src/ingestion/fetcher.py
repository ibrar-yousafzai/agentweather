"""API Fetcher module for collecting live and historical weather data."""
import requests
from typing import Dict, Any, Optional
from src.config import OPENWEATHER_API_KEY, CITY_COORDINATES


class WeatherDataFetcher:
    """Fetcher for external weather APIs."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or OPENWEATHER_API_KEY

    def fetch_current_weather(self, city: str) -> Dict[str, Any]:
        """Fetch current weather for a specified city."""
        coords = CITY_COORDINATES.get(city)
        if not coords:
            raise ValueError(f"Unknown city: {city}. Please provide coordinates.")

        url = "https://api.openweathermap.org/data/2.5/weather"
        params = {
            "lat": coords["lat"],
            "lon": coords["lon"],
            "appid": self.api_key,
            "units": "metric",
        }
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
