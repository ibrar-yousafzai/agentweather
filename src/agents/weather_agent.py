"""Weather Agent implementation."""
from typing import Dict, Any


class WeatherAgent:
    """Agent that synthesizes weather information, predictions, and recommendations."""

    def __init__(self, model_name: str = "gemini-2.5-flash"):
        self.model_name = model_name

    def generate_advisory(self, current_weather: Dict[str, Any], forecast: Dict[str, Any]) -> str:
        """Generate human-readable weather advisories and clothing/activity suggestions."""
        # Placeholder logic: can be integrated with Gemini API / LLMs
        temp = current_weather.get("temp", "N/A")
        condition = current_weather.get("condition", "clear")
        return f"Current temperature is {temp}°C with {condition}. Plan your day accordingly."
