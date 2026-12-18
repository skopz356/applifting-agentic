from dataclasses import dataclass, field
import os
from pathlib import Path


def _load_dotenv() -> None:
    """Load key=value pairs from .env if present without overriding existing env vars."""
    for candidate in (Path(".env"), Path(__file__).resolve().parents[2] / ".env"):
        if not candidate.is_file():
            continue
        for raw_line in candidate.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))
        break


_load_dotenv()


def _parse_cors_origins(raw: str) -> list[str]:
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


@dataclass(frozen=True)
class Settings:
    """Application settings loaded from environment variables."""

    open_weather_api_key: str = field(
        default_factory=lambda: os.getenv("OPEN_WEATHER_API_KEY", "")
    )
    open_weather_url: str = field(
        default_factory=lambda: os.getenv(
            "OPEN_WEATHER_URL", "https://api.openweathermap.org/data/2.5/weather"
        )
    )
    admin_token: str = field(default_factory=lambda: os.getenv("ADMIN_TOKEN", ""))
    db_path: str = field(default_factory=lambda: os.getenv("DB_PATH", "weather.db"))
    cors_origins: list[str] = field(
        default_factory=lambda: _parse_cors_origins(
            os.getenv("CORS_ORIGINS", "http://localhost:5173")
        )
    )
    debug: bool = field(
        default_factory=lambda: os.getenv("DEBUG", "false").lower() == "true"
    )


settings = Settings()
