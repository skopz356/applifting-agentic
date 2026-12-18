from collections.abc import Generator
from datetime import datetime, timezone
import sqlite3

from weather_api.config import settings

DEFAULT_CITIES = ("Prague,CZ", "Barcelona,ES", "Banff,CA", "Dubai,AE")


def init_db(db_path: str | None = None) -> None:
    """Initialize SQLite schema and seed default cities if empty."""
    target_path = db_path or settings.db_path
    with sqlite3.connect(target_path) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS cities (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, created TEXT)"
        )
        conn.execute(
            "CREATE TABLE IF NOT EXISTS searches (id INTEGER PRIMARY KEY AUTOINCREMENT, city TEXT, searched_at TEXT)"
        )
        count = conn.execute("SELECT COUNT(*) FROM cities").fetchone()[0]
        if count == 0:
            now = datetime.now(timezone.utc).isoformat()
            conn.executemany(
                "INSERT INTO cities (name, created) VALUES (?, ?)",
                [(city, now) for city in DEFAULT_CITIES],
            )
        conn.commit()


def get_db() -> Generator[sqlite3.Connection, None, None]:
    """Yield a per-request SQLite connection."""
    conn = sqlite3.connect(settings.db_path, check_same_thread=False)
    try:
        yield conn
    finally:
        conn.close()
