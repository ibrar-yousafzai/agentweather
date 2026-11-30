from src.config import DEFAULT_CITY, CITY_COORDINATES, TARGET_METRICS, ALERT_THRESHOLDS


def test_default_city_in_coordinates():
    assert DEFAULT_CITY in CITY_COORDINATES
    assert "lat" in CITY_COORDINATES[DEFAULT_CITY]
    assert "lon" in CITY_COORDINATES[DEFAULT_CITY]


def test_target_metrics_defined():
    expected_metrics = [
        "aqi",
        "temperature",
        "precipitation_prob",
        "precipitation_mm",
        "humidity",
        "uv_index",
        "wind_speed",
        "wind_deg",
    ]
    for metric in expected_metrics:
        assert metric in TARGET_METRICS


def test_alert_thresholds_exist():
    assert "aqi" in ALERT_THRESHOLDS
    assert "temperature" in ALERT_THRESHOLDS
    assert "uv_index" in ALERT_THRESHOLDS
    assert "wind_speed" in ALERT_THRESHOLDS
