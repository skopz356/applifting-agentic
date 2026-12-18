from datetime import datetime, timezone
import sqlite3


def list_cities_with_search_counts(
    db: sqlite3.Connection,
    search: str = "",
) -> list[tuple[int, str, int]]:
    """Return (id, name, search_count) rows filtered by city name."""
    query = """
        SELECT c.id, c.name, COUNT(s.id) AS search_count
        FROM cities c
        LEFT JOIN searches s ON s.city = c.name
        WHERE c.name LIKE ?
        GROUP BY c.id, c.name
        ORDER BY c.id
    """
    return db.execute(query, (f"%{search}%",)).fetchall()


def city_exists(db: sqlite3.Connection, name: str) -> bool:
    """Return True if a city with the given name exists (case-insensitive)."""
    row = db.execute(
        "SELECT 1 FROM cities WHERE LOWER(name) = LOWER(?) LIMIT 1",
        (name,),
    ).fetchone()
    return row is not None


def create_city(db: sqlite3.Connection, name: str) -> int:
    """Insert a new city and return its generated id."""
    now = datetime.now(timezone.utc).isoformat()
    cursor = db.execute(
        "INSERT INTO cities (name, created) VALUES (?, ?)",
        (name, now),
    )
    db.commit()
    return int(cursor.lastrowid)


def delete_city(db: sqlite3.Connection, city_id: int) -> bool:
    """Delete a city by id and return True if a row was removed."""
    cursor = db.execute("DELETE FROM cities WHERE id = ?", (city_id,))
    db.commit()
    return cursor.rowcount > 0


def record_search(db: sqlite3.Connection, city: str) -> None:
    """Log a weather search query."""
    now = datetime.now(timezone.utc).isoformat()
    db.execute(
        "INSERT INTO searches (city, searched_at) VALUES (?, ?)",
        (city, now),
    )
    db.commit()
