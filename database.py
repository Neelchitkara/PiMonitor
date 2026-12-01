from datetime import datetime, timedelta, timezone
import os
from pathlib import Path
import sqlite3


DEFAULT_DATABASE_PATH = Path(__file__).parent / "data" / "pimonitor.db"


def _resolve_database_path(database_path=None):
    if database_path is not None:
        return Path(database_path)

    configured_path = os.environ.get("PIMONITOR_DB_PATH")
    if configured_path:
        return Path(configured_path)

    return DEFAULT_DATABASE_PATH


def _connect(database_path=None):
    path = _resolve_database_path(database_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(path, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def _utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def init_database(database_path=None):
    with _connect(database_path) as connection:
        connection.executescript(
            """
            PRAGMA journal_mode = WAL;

            CREATE TABLE IF NOT EXISTS system_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                recorded_at TEXT NOT NULL,
                cpu_temperature REAL NOT NULL,
                cpu_usage REAL NOT NULL,
                ram_usage REAL NOT NULL,
                disk_usage REAL NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_system_metrics_recorded_at
            ON system_metrics(recorded_at);

            CREATE TABLE IF NOT EXISTS motion_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                detected_at TEXT NOT NULL,
                region_count INTEGER NOT NULL CHECK(region_count > 0)
            );

            CREATE INDEX IF NOT EXISTS idx_motion_events_detected_at
            ON motion_events(detected_at);
            """
        )


def record_system_metrics(metrics, recorded_at=None, database_path=None):
    timestamp = recorded_at or _utc_now()

    with _connect(database_path) as connection:
        connection.execute(
            """
            INSERT INTO system_metrics (
                recorded_at,
                cpu_temperature,
                cpu_usage,
                ram_usage,
                disk_usage
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                timestamp,
                metrics["temperature"],
                metrics["cpu_usage"],
                metrics["ram_usage"],
                metrics["disk_usage"],
            ),
        )


def get_metric_history(minutes=60, limit=500, database_path=None):
    cutoff = (
        datetime.now(timezone.utc) - timedelta(minutes=minutes)
    ).isoformat(timespec="seconds")

    with _connect(database_path) as connection:
        rows = connection.execute(
            """
            SELECT *
            FROM (
                SELECT
                    recorded_at,
                    cpu_temperature,
                    cpu_usage,
                    ram_usage,
                    disk_usage
                FROM system_metrics
                WHERE recorded_at >= ?
                ORDER BY recorded_at DESC
                LIMIT ?
            )
            ORDER BY recorded_at ASC
            """,
            (cutoff, limit),
        ).fetchall()

    return [dict(row) for row in rows]


def get_metric_summary(minutes=1440, database_path=None):
    cutoff = (
        datetime.now(timezone.utc) - timedelta(minutes=minutes)
    ).isoformat(timespec="seconds")

    with _connect(database_path) as connection:
        row = connection.execute(
            """
            SELECT
                COUNT(*) AS sample_count,
                ROUND(AVG(cpu_temperature), 1) AS average_temperature,
                ROUND(MAX(cpu_temperature), 1) AS maximum_temperature,
                ROUND(AVG(cpu_usage), 1) AS average_cpu_usage,
                ROUND(MAX(cpu_usage), 1) AS maximum_cpu_usage,
                ROUND(AVG(ram_usage), 1) AS average_ram_usage
            FROM system_metrics
            WHERE recorded_at >= ?
            """,
            (cutoff,),
        ).fetchone()

    return dict(row)


def record_motion_event(region_count, detected_at=None, database_path=None):
    timestamp = detected_at or _utc_now()

    with _connect(database_path) as connection:
        connection.execute(
            """
            INSERT INTO motion_events (detected_at, region_count)
            VALUES (?, ?)
            """,
            (timestamp, region_count),
        )


def get_motion_events(limit=20, database_path=None):
    with _connect(database_path) as connection:
        rows = connection.execute(
            """
            SELECT detected_at, region_count
            FROM motion_events
            ORDER BY detected_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return [dict(row) for row in rows]
