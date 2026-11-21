"""
Lazarus-Twin: SQLite Black-Box Database Initialization & Schema Engine.
Sets up connection factories, WAL mode, and foundational telemetry schemas.
"""

from pathlib import Path
import sqlite3
from typing import List, Union

DEFAULT_DB_PATH = Path("lazarus.db")

SCHEMA_SQL = """
-- 1. Telemetry and hardware metrics table
CREATE TABLE IF NOT EXISTS system_metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp REAL NOT NULL,
    cpu_percent REAL NOT NULL,
    ram_percent REAL NOT NULL,
    ram_used_mb REAL NOT NULL,
    swap_percent REAL NOT NULL
);

-- 2. Configuration file tamper and diff history
CREATE TABLE IF NOT EXISTS config_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp REAL NOT NULL,
    filepath TEXT NOT NULL,
    file_hash TEXT NOT NULL,
    diff_summary TEXT
);

-- 3. Incident and crash records
CREATE TABLE IF NOT EXISTS incidents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp REAL NOT NULL,
    event_type TEXT NOT NULL,
    severity TEXT NOT NULL,
    description TEXT NOT NULL
);

-- Helpful indices for timestamp queries
CREATE INDEX IF NOT EXISTS idx_metrics_timestamp ON system_metrics(timestamp);
CREATE INDEX IF NOT EXISTS idx_config_timestamp ON config_events(timestamp);
CREATE INDEX IF NOT EXISTS idx_incidents_timestamp ON incidents(timestamp);
"""


def get_connection(db_path: Union[str, Path] = DEFAULT_DB_PATH) -> sqlite3.Connection:
    """
    Establish a connection to the SQLite database with WAL mode and foreign keys enabled.
    Sets row_factory to sqlite3.Row for dict-like column access.
    """
    path = Path(db_path)
    if path.parent and not path.parent.exists():
        path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row

    # Performance and integrity pragmas for Arch Linux daemon workloads
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path: Union[str, Path] = DEFAULT_DB_PATH) -> None:
    """
    Initialize all database tables and indices using executescript.
    Idempotent: safe to run multiple times without corrupting existing data.
    """
    with get_connection(db_path) as conn:
        conn.executescript(SCHEMA_SQL)


def get_table_names(db_path: Union[str, Path] = DEFAULT_DB_PATH) -> List[str]:
    """Retrieve all user table names currently in the SQLite database."""
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name;"
        )
        return [row["name"] for row in cursor.fetchall()]


if __name__ == "__main__":
    print(f"[*] Initializing database at {DEFAULT_DB_PATH}...")
    init_db(DEFAULT_DB_PATH)
    tables = get_table_names(DEFAULT_DB_PATH)
    print(f"[+] Database initialized successfully! Tables created: {tables}")
