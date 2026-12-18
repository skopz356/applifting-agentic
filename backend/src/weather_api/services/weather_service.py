import time
from typing import Literal

from fastapi import HTTPException, status
import requests

from weather_api.config import settings

Units = Literal["metric", "imperial"]

CACHE_TTL_SECONDS = 300
_cache: dict[tuple[str, str], tuple[float, dict]] = {}


def clear_cache() -> None:
    """Clear the in-memory weather cache."""
    _cache.clear()


def get_cache_size() -> int:
    """Return number of entries currently in cache."""
    return len(_cache)


def get_weather(city: str, units: Units = "metric") -> dict:
    """Fetch current weather for a city with (city, units) TTL caching."""
    normalized_city = city.strip()
    cache_key = (normalized_city.lower(), units)
    cached = _cache.get(cache_key)
    if cached is not None:
        cached_at, payload = cached
        if time.monotonic() - cached_at < CACHE_TTL_SECONDS:
            return payload
        del _cache[cache_key]

    if not settings.open_weather_api_key:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Weather API key is not configured",
        )

    try:
        res = requests.get(
            settings.open_weather_url,
            params={
                "q": normalized_city,
                "appid": settings.open_weather_api_key,
                "units": units,
            },
            timeout=10,
        )
        if res.status_code == status.HTTP_404_NOT_FOUND:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"City '{normalized_city}' not found",
            )
        res.raise_for_status()
        data = res.json()
    except HTTPException:
        raise
    except (requests.RequestException, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Upstream weather service unavailable",
        ) from exc

    weather_list = data.get("weather") or []
    weather_info = weather_list[0] if weather_list else {}
    main_info = data["main"]
    wind_info = data.get("wind", {})
    sys_info = data.get("sys", {})

    result = {
        "id": data["id"],
        "name": data["name"],
        "country": sys_info.get("country", ""),
        "description": weather_info.get("description", ""),
        "icon": weather_info.get("icon", ""),
        "temp": round(main_info["temp"]),
        "feelsLike": round(main_info["feels_like"]),
        "tempMin": round(main_info["temp_min"]),
        "tempMax": round(main_info["temp_max"]),
        "pressure": main_info["pressure"],
        "humidity": main_info["humidity"],
        "windSpeed": wind_info.get("speed", 0),
        "windDeg": wind_info.get("deg"),
        "visibility": data.get("visibility"),
        "sunrise": sys_info.get("sunrise"),
        "sunset": sys_info.get("sunset"),
        "units": units,
    }

    _cache[cache_key] = (time.monotonic(), result)
    return result


def check_upstream_health() -> int | None:
    """Check OpenWeatherMap reachability without exposing credentials."""
    if not settings.open_weather_api_key:
        return None
    try:
        res = requests.get(
            settings.open_weather_url,
            params={"q": "Prague,CZ", "appid": settings.open_weather_api_key},
            timeout=5,
        )
        return res.status_code
    except requests.RequestException:
        return None
