from src.config import DEFAULT_CITY, CITY_COORDINATES


def test_default_city_in_coordinates():
    assert DEFAULT_CITY in CITY_COORDINATES
    assert "lat" in CITY_COORDINATES[DEFAULT_CITY]
    assert "lon" in CITY_COORDINATES[DEFAULT_CITY]
