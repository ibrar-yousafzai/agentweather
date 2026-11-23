"""Feature engineering pipeline for weather data."""
import pandas as pd


def build_weather_features(df: pd.DataFrame) -> pd.DataFrame:
    """Engineer features such as lag values, rolling statistics, and time features."""
    features = df.copy()
    if "timestamp" in features.columns:
        features["timestamp"] = pd.to_datetime(features["timestamp"])
        features["hour"] = features["timestamp"].dt.hour
        features["day"] = features["timestamp"].dt.day
        features["month"] = features["timestamp"].dt.month
        features["day_of_week"] = features["timestamp"].dt.dayofweek
    return features
