from fastapi import HTTPException, status
from fastapi.testclient import TestClient
import pytest

from weather_api import config, db, main
from weather_api.config import Settings
from weather_api.routers import cities as cities_router
from weather_api.routers import weather as weather_router


def _sample_weather(name: str = "Prague", country: str = "CZ", units: str = "metric") -> dict:
    return {
        "id": 3067696,
        "name": name,
        "country": country,
        "description": "clear sky",
        "icon": "01d",
        "temp": 18,
        "feelsLike": 17,
        "tempMin": 16,
        "tempMax": 20,
        "pressure": 1015,
        "humidity": 55,
        "windSpeed": 3.5,
        "windDeg": 180,
        "visibility": 10000,
        "sunrise": 1700000000,
        "sunset": 1700040000,
        "units": units,
    }


@pytest.fixture()
def client(tmp_path, monkeypatch):
    test_db = tmp_path / "test_weather.db"
    test_settings = Settings(
        open_weather_api_key="test-key",
        admin_token="test-admin-token",
        db_path=str(test_db),
    )
    monkeypatch.setattr(config, "settings", test_settings)
    monkeypatch.setattr(db, "settings", test_settings)
    monkeypatch.setattr(main, "settings", test_settings)
    monkeypatch.setattr(cities_router, "settings", test_settings)

    def fake_get_weather(city: str, units: str = "metric") -> dict:
        normalized = city.strip().lower()
        if normalized in {"atlantis123", "unknowncity"}:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"City '{city}' not found",
            )
        if normalized.startswith("london"):
            return _sample_weather(name="London", country="GB", units=units)
        if normalized.startswith("brno"):
            return _sample_weather(name="Brno", country="CZ", units=units)
        return _sample_weather(name="Prague", country="CZ", units=units)

    monkeypatch.setattr(cities_router, "get_weather", fake_get_weather)
    monkeypatch.setattr(weather_router, "get_weather", fake_get_weather)

    with TestClient(main.app) as test_client:
        yield test_client


def test_health(client: TestClient):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_weather(client: TestClient):
    response = client.get("/api/weather?city=Prague,CZ")
    assert response.status_code == 200
    assert response.json()["name"] == "Prague"


def test_weather_imperial(client: TestClient):
    response = client.get("/api/weather?city=Prague,CZ&units=imperial")
    assert response.status_code == 200
    assert response.json()["units"] == "imperial"


def test_weather_unknown_city(client: TestClient):
    response = client.get("/api/weather?city=Atlantis123")
    assert response.status_code == 404


def test_cities_seeded(client: TestClient):
    response = client.get("/api/cities")
    assert response.status_code == 200
    assert len(response.json()) == 4


def test_add_city_success_and_canonicalizes_name(client: TestClient):
    response = client.post("/api/cities", json={"name": "  london  "})
    assert response.status_code == 201
    payload = response.json()
    assert payload["name"] == "London,GB"
    assert payload["searches"] == 0
    assert payload["weather"]["name"] == "London"
    assert payload["weather"]["country"] == "GB"


def test_add_city_empty_returns_400(client: TestClient):
    response = client.post("/api/cities", json={"name": "   "})
    assert response.status_code == 400


def test_add_city_too_long_returns_400(client: TestClient):
    response = client.post("/api/cities", json={"name": "a" * 101})
    assert response.status_code == 400


def test_add_city_duplicate_raw_returns_409(client: TestClient):
    response = client.post("/api/cities", json={"name": "prague,cz"})
    assert response.status_code == 409


def test_add_city_duplicate_canonicalized_returns_409(client: TestClient):
    response = client.post("/api/cities", json={"name": "prague"})
    assert response.status_code == 409


def test_add_city_unknown_returns_404(client: TestClient):
    response = client.post("/api/cities", json={"name": "Atlantis123"})
    assert response.status_code == 404


def test_delete_city(client: TestClient):
    response = client.delete(
        "/api/cities/1",
        headers={"Authorization": "Bearer test-admin-token"},
    )
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
