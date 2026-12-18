from fastapi import APIRouter

from weather_api.services.weather_service import check_upstream_health, get_cache_size

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict:
    """Return service health and upstream reachability."""
    return {
        "status": "ok",
        "upstreamStatus": check_upstream_health(),
        "cached": get_cache_size(),
    }
