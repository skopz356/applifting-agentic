import secrets
import sqlite3

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status

from weather_api.config import settings
from weather_api.db import get_db
from weather_api.repositories.city_repository import (
    create_city,
    delete_city as delete_city_row,
    list_cities_with_search_counts,
)
from weather_api.services.weather_service import get_weather

router = APIRouter(prefix="/cities", tags=["cities"])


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

    city_id = create_city(db, name)
    return {"id": city_id, "name": name}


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
