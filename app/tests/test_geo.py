"""Tests for the geo service: direction calculation and API parsing."""

from app.services.geo import get_direction

# NYC coords: lat=40.7484, lon=-73.9967


def test_direction_northeast():
    # Higher lat, higher lon than NYC
    assert get_direction(41.0, -70.0) == "NE"


def test_direction_northwest():
    # Higher lat, lower lon
    assert get_direction(41.0, -80.0) == "NW"


def test_direction_southeast():
    # Lower lat, higher lon
    assert get_direction(39.0, -70.0) == "SE"


def test_direction_southwest():
    # Lower lat, lower lon (e.g., Los Angeles)
    assert get_direction(34.05, -118.24) == "SW"


def test_direction_exact_nyc_is_north_east():
    """On the boundary: same coords as NYC → NE (>= logic)."""
    assert get_direction(40.7484, -73.9967) == "NE"
