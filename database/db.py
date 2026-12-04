import hashlib
import os
import sqlite3
from datetime import datetime, timezone

from config.settings import settings


def _connect() -> sqlite3.Connection:
    parent = os.path.dirname(settings.database_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    connection = sqlite3.connect(settings.database_path)
    connection.execute(
        """CREATE TABLE IF NOT EXISTS lookups (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            number_digest TEXT NOT NULL,
            masked_number TEXT NOT NULL,
            created_at TEXT NOT NULL
        )"""
    )
    return connection


def _digest(number: str) -> str:
    secret = os.getenv("HISTORY_HASH_KEY", "phonescope-local-history")
    return hashlib.sha256((secret + number).encode()).hexdigest()


def _mask(number: str) -> str:
    return number[:4] + "••••" + number[-2:] if len(number) > 7 else "••••"


async def init_db() -> None:
    with _connect() as connection:
        connection.commit()


async def add_lookup(user_id: int, number: str) -> None:
    with _connect() as connection:
        connection.execute(
            "INSERT INTO lookups(user_id, number_digest, masked_number, created_at) VALUES (?, ?, ?, ?)",
            (user_id, _digest(number), _mask(number), datetime.now(timezone.utc).isoformat(timespec="seconds")),
        )
        connection.commit()


async def get_history(user_id: int, limit: int = 10) -> list[tuple[str, str]]:
    with _connect() as connection:
        rows = connection.execute(
            "SELECT masked_number, created_at FROM lookups WHERE user_id = ? ORDER BY id DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
    return [(row[0], row[1].replace("T", " ")[:19] + " UTC") for row in rows]
