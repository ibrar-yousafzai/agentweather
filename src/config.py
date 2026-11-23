import os
from pathlib import Path
from dotenv import load_dotenv

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")

# API Keys
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Default Location Constants
DEFAULT_CITY = os.getenv("DEFAULT_CITY", "Karachi")
DEFAULT_LATITUDE = float(os.getenv("DEFAULT_LATITUDE", 24.8607))
DEFAULT_LONGITUDE = float(os.getenv("DEFAULT_LONGITUDE", 67.0011))

# Common City Coordinates Dictionary
CITY_COORDINATES = {
    "Karachi": {"lat": 24.8607, "lon": 67.0011, "country": "PK"},
    "Lahore": {"lat": 31.5204, "lon": 74.3587, "country": "PK"},
    "Islamabad": {"lat": 33.6844, "lon": 73.0479, "country": "PK"},
    "London": {"lat": 51.5074, "lon": -0.1278, "country": "GB"},
    "New York": {"lat": 40.7128, "lon": -74.0060, "country": "US"},
    "Tokyo": {"lat": 35.6762, "lon": 139.6503, "country": "JP"},
}

# Directories
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"
