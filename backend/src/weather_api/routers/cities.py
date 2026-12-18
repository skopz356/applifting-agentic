import secrets
import sqlite3

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status

from weather_api.config import settings
from weather_api.db import get_db
from weather_api.repositories.city_repository import (
    city_exists,
    create_city,
    delete_city as delete_city_row,
    list_cities_with_search_counts,
)
from weather_api.services.weather_service import get_weather

router = APIRouter(prefix="/cities", tags=["cities"])
MAX_CITY_NAME_LENGTH = 100


def verify_admin_token(authorization: str | None = Header(default=None)) -> None:
    """Verify Bearer token against configured ADMIN_TOKEN."""
    if not settings.admin_token:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin authentication is not configured",
        )
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid Authorization header",
        )
    token = authorization.removeprefix("Bearer ").strip()
    if not secrets.compare_digest(token, settings.admin_token):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid admin token",
        )


@router.get("")
def list_cities(
    search: str = "",
    db: sqlite3.Connection = Depends(get_db),
) -> list[dict]:
    """List saved cities with search counts and current weather."""
    rows = list_cities_with_search_counts(db, search.strip())
    result = []
    for city_id, name, searches in rows:
        try:
            weather_data: dict | None = get_weather(name)
        except HTTPException:
            weather_data = None
        result.append(
            {
                "id": city_id,
                "name": name,
                "searches": searches,
                "weather": weather_data,
            }
        )
    return result


@router.post("", status_code=status.HTTP_201_CREATED)
async def add_city(
    request: Request,
    db: sqlite3.Connection = Depends(get_db),
) -> dict:
    """Create a new saved city."""
    try:
        body = await request.json()
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid JSON body",
        ) from exc

    if not isinstance(body, dict) or not isinstance(body.get("name"), str):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Field 'name' must be a non-empty string",
        )

    name = body["name"].strip()
    if not name:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Field 'name' must be a non-empty string",
        )
    if len(name) > MAX_CITY_NAME_LENGTH:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Field 'name' must be at most {MAX_CITY_NAME_LENGTH} characters",
        )

    if city_exists(db, name):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"City '{name}' already exists",
        )

    weather_data = get_weather(name)
    resolved_name = str(weather_data.get("name") or name).strip()
    country = str(weather_data.get("country") or "").strip()
    canonical_name = f"{resolved_name},{country}" if country else resolved_name

    if canonical_name.lower() != name.lower() and city_exists(db, canonical_name):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"City '{canonical_name}' already exists",
        )

    try:
        city_id = create_city(db, canonical_name)
    except sqlite3.IntegrityError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"City '{canonical_name}' already exists",
        ) from exc

    return {
        "id": city_id,
        "name": canonical_name,
        "searches": 0,
        "weather": weather_data,
    }


@router.delete("/{city_id}")
def delete_city(
    city_id: int,
    _: None = Depends(verify_admin_token),
    db: sqlite3.Connection = Depends(get_db),
) -> dict:
    """Delete a saved city by id (admin only)."""
    deleted = delete_city_row(db, city_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="City not found",
        )
    return {"status": "ok"}
