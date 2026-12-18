import sqlite3

from fastapi import APIRouter, Depends, Query

from weather_api.db import get_db
from weather_api.repositories.city_repository import record_search
from weather_api.services.weather_service import Units, get_weather

router = APIRouter(tags=["weather"])


@router.get("/weather")
def weather(
    city: str = Query(..., min_length=1),
    units: Units = "metric",
    db: sqlite3.Connection = Depends(get_db),
) -> dict:
    """Fetch current weather for a city and record the search."""
    normalized_city = city.strip()
    record_search(db, normalized_city)
    return get_weather(normalized_city, units)
