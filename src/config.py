"""AgentWeather Configuration & Constants.

Defines target metrics, API endpoints, location coordinates,
hazard thresholds for alerting, and Hopsworks feature store parameters.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Base Directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")

# ---------------------------------------------------------------------------
# API Credentials
# ---------------------------------------------------------------------------
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "")
AQICN_API_TOKEN = os.getenv("AQICN_API_TOKEN", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
HOPSWORKS_API_KEY = os.getenv("HOPSWORKS_API_KEY", "")
HOPSWORKS_PROJECT_NAME = os.getenv("HOPSWORKS_PROJECT_NAME", "agentweather")

# ---------------------------------------------------------------------------
# Target Location (Default: Karachi, Pakistan - can be overridden via .env)
# ---------------------------------------------------------------------------
DEFAULT_CITY = os.getenv("DEFAULT_CITY", "Karachi")
DEFAULT_LATITUDE = float(os.getenv("DEFAULT_LATITUDE", 24.8607))
DEFAULT_LONGITUDE = float(os.getenv("DEFAULT_LONGITUDE", 67.0011))

CITY_COORDINATES = {
    "Karachi": {"lat": 24.8607, "lon": 67.0011, "country": "PK"},
    "Lahore": {"lat": 31.5204, "lon": 74.3587, "country": "PK"},
    "Islamabad": {"lat": 33.6844, "lon": 73.0479, "country": "PK"},
    "London": {"lat": 51.5074, "lon": -0.1278, "country": "GB"},
    "New York": {"lat": 40.7128, "lon": -74.0060, "country": "US"},
    "Tokyo": {"lat": 35.6762, "lon": 139.6503, "country": "JP"},
}

# ---------------------------------------------------------------------------
# Target Forecasting Metrics (24-Hour Horizon)
# ---------------------------------------------------------------------------
TARGET_METRICS = [
    "aqi",                  # Air Quality Index (unitless index)
    "temperature",          # Ambient Temperature (°C)
    "precipitation_prob",   # Rain / Precip Probability (%)
    "precipitation_mm",     # Precipitation volume (mm)
    "humidity",             # Relative Humidity (%)
    "uv_index",             # Ultraviolet Radiation Index
    "wind_speed",           # Wind Speed (m/s)
    "wind_deg",             # Wind Direction (degrees 0-360)
]

# ---------------------------------------------------------------------------
# API Endpoints
# ---------------------------------------------------------------------------
OPENWEATHER_CURRENT_URL = "https://api.openweathermap.org/data/2.5/weather"
OPENWEATHER_FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"
OPENWEATHER_AIR_POLLUTION_URL = "https://api.openweathermap.org/data/2.5/air_pollution"
OPENWEATHER_ONECALL_URL = "https://api.openweathermap.org/data/3.0/onecall"
AQICN_FEED_URL = "https://api.waqi.info/feed"

# ---------------------------------------------------------------------------
# Hazard & Alert Thresholds (Used by Alert Agent)
# ---------------------------------------------------------------------------
ALERT_THRESHOLDS = {
    "aqi": {
        "moderate": 50,
        "unhealthy_sensitive": 100,
        "unhealthy": 150,
        "very_unhealthy": 200,
        "hazardous": 300,
    },
    "temperature": {
        "extreme_cold": 5.0,     # °C
        "extreme_heat": 40.0,    # °C
        "heatwave_warning": 43.0,
    },
    "uv_index": {
        "moderate": 3.0,
        "high": 6.0,
        "very_high": 8.0,
        "extreme": 11.0,
    },
    "wind_speed": {
        "high_wind": 13.8,       # ~50 km/h or ~31 mph
        "gale": 17.2,            # ~62 km/h
        "storm": 24.5,           # ~88 km/h
    },
    "precipitation_mm": {
        "heavy_rain": 15.0,      # mm per hour
        "torrential": 30.0,
    },
    "humidity": {
        "very_dry": 20.0,        # %
        "oppressive": 85.0,      # %
    }
}

# ---------------------------------------------------------------------------
# Local Storage Directories
# ---------------------------------------------------------------------------
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
MODELS_DIR = BASE_DIR / "models"
LOGS_DIR = BASE_DIR / "logs"

for directory in [DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR, MODELS_DIR, LOGS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)
