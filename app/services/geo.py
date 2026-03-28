"""
Service for fetching geo data from the zippopotam.us API
and computing compass direction relative to New York City.
"""

import logging
import httpx
from fastapi import HTTPException, status

logger = logging.getLogger(__name__)

ZIPPOPOTAM_URL = "https://api.zippopotam.us/us/{postcode}"

# New York City (postcode 10001) reference coordinates
NYC_LAT = 40.7484
NYC_LON = -73.9967


def get_direction(lat: float, lon: float) -> str:
    """
    Compute compass quadrant (NE/NW/SE/SW) relative to NYC.
    Simple comparison — no trig needed since we only need quadrant.
    """
    ns = "N" if lat >= NYC_LAT else "S"
    ew = "E" if lon >= NYC_LON else "W"
    return ns + ew


def fetch_geo_data(postcode: str) -> dict:
    """
    Call zippopotam.us API synchronously and return lat/lon/direction.
    Returns: {"latitude": float, "longitude": float, "direction_from_new_york": str}
    """
    url = ZIPPOPOTAM_URL.format(postcode=postcode)
    logger.info("Fetching geo data for postcode=%s from %s", postcode, url)
    try:
        response = httpx.get(url, timeout=5.0)
    except httpx.RequestError as e:
        logger.error("Network error fetching geo data: %s", e)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Could not reach postcode API. Try again later.",
        )

    if response.status_code == 404:
        logger.warning("Postcode not found: %s", postcode)
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Postcode '{postcode}' not found in zippopotam.us",
        )

    if response.status_code != 200:
        logger.error("Unexpected status from postcode API: %s", response.status_code)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Unexpected error from postcode API",
        )

    data = response.json()
    place = data["places"][0]
    lat = float(place["latitude"])
    lon = float(place["longitude"])
    direction = get_direction(lat, lon)
    logger.info("Geo data for %s: lat=%s lon=%s dir=%s", postcode, lat, lon, direction)
    return {"latitude": lat, "longitude": lon, "direction_from_new_york": direction}
