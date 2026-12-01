from datetime import datetime, timezone
from pathlib import Path
import sqlite3
import time
from typing import Any, Dict, List, Optional, Union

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

-- Helpful indices for timestamp & query performance
CREATE INDEX IF NOT EXISTS idx_metrics_timestamp ON system_metrics(timestamp);
CREATE INDEX IF NOT EXISTS idx_metrics_ram_percent ON system_metrics(ram_percent);
CREATE INDEX IF NOT EXISTS idx_config_timestamp ON config_events(timestamp);
CREATE INDEX IF NOT EXISTS idx_incidents_timestamp ON incidents(timestamp);
"""

def get_connection(db_path: Union[str, Path] = DEFAULT_DB_PATH) -> sqlite3.Connection:
    path = Path(db_path)
    if path.parent and not path.parent.exists():
        path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row

    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path: Union[str, Path] = DEFAULT_DB_PATH) -> None:
    with get_connection(db_path) as conn:
        conn.executescript(SCHEMA_SQL)


def get_table_names(db_path: Union[str, Path] = DEFAULT_DB_PATH) -> List[str]:
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name;"
        )
        return [row["name"] for row in cursor.fetchall()]

def record_metric(cpu_percent: float, ram_percent: float, ram_used_mb: float, swap_percent: float, timestamp: Optional[float] = None, db_path: Union[str, Path] = DEFAULT_DB_PATH) -> int:
    if timestamp is None:
        timestamp = time.time()

    query = """
    INSERT INTO system_metrics (timestamp, cpu_percent, ram_percent, ram_used_mb, swap_percent)
    VALUES (?, ?, ?, ?, ?);
    """
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            query,
            (float(timestamp), float(cpu_percent), float(ram_percent), float(ram_used_mb), float(swap_percent)),
        )
        return cursor.lastrowid


def record_config_event(filepath: Union[str, Path], file_hash: str, diff_summary: Optional[str] = None, timestamp: Optional[float] = None, db_path: Union[str, Path] = DEFAULT_DB_PATH) -> int:
    if timestamp is None:
        timestamp = time.time()

    query = """
    INSERT INTO config_events (timestamp, filepath, file_hash, diff_summary)
    VALUES (?, ?, ?, ?);
    """
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            query,
            (float(timestamp), str(filepath), str(file_hash), diff_summary),
        )
        return cursor.lastrowid


def record_incident(event_type: str, severity: str, description: str, timestamp: Optional[float] = None, db_path: Union[str, Path] = DEFAULT_DB_PATH) -> int:
    if timestamp is None:
        timestamp = time.time()

    query = """
    INSERT INTO incidents (timestamp, event_type, severity, description)
    VALUES (?, ?, ?, ?);
    """
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            query,
            (float(timestamp), str(event_type), str(severity), str(description)),
        )
        return cursor.lastrowid


def get_recent_metrics(limit: int = 10,db_path: Union[str, Path] = DEFAULT_DB_PATH) -> List[Dict[str, Any]]:
    query = """
    SELECT id, timestamp, cpu_percent, ram_percent, ram_used_mb, swap_percent
    FROM system_metrics
    ORDER BY timestamp DESC
    LIMIT ?;
    """
    with get_connection(db_path) as conn:
        cursor = conn.execute(query, (limit,))
        return [dict(row) for row in cursor.fetchall()]


def get_ram_spikes(threshold_percent: float = 80.0, limit: int = 10, db_path: Union[str, Path] = DEFAULT_DB_PATH) -> List[Dict[str, Any]]:
    query = """
    SELECT id, timestamp, cpu_percent, ram_percent, ram_used_mb, swap_percent
    FROM system_metrics
    WHERE ram_percent >= ?
    ORDER BY timestamp DESC
    LIMIT ?;
    """
    with get_connection(db_path) as conn:
        cursor = conn.execute(query, (float(threshold_percent), limit))
        return [dict(row) for row in cursor.fetchall()]


def get_recent_config_events(limit: int = 10, db_path: Union[str, Path] = DEFAULT_DB_PATH) -> List[Dict[str, Any]]:
    query = """
    SELECT id, timestamp, filepath, file_hash, diff_summary
    FROM config_events
    ORDER BY timestamp DESC
    LIMIT ?;
    """
    with get_connection(db_path) as conn:
        cursor = conn.execute(query, (limit,))
        return [dict(row) for row in cursor.fetchall()]


def get_recent_incidents(limit: int = 10, db_path: Union[str, Path] = DEFAULT_DB_PATH) -> List[Dict[str, Any]]:
    query = """
    SELECT id, timestamp, event_type, severity, description
    FROM incidents
    ORDER BY timestamp DESC
    LIMIT ?;
    """
    with get_connection(db_path) as conn:
        cursor = conn.execute(query, (limit,))
        return [dict(row) for row in cursor.fetchall()]
