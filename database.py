from datetime import datetime, timezone
from pathlib import Path
import sqlite3


DATABASE_PATH = Path(__file__).parent / "data" / "pimonitor.db"


def connect():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_database():
    with connect() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS system_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                recorded_at TEXT NOT NULL,
                cpu_temperature REAL NOT NULL,
                cpu_usage REAL NOT NULL,
                ram_usage REAL NOT NULL,
                disk_usage REAL NOT NULL
            )
            """
        )


def record_system_metrics(metrics):
    recorded_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    with connect() as connection:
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
                recorded_at,
                metrics["temperature"],
                metrics["cpu_usage"],
                metrics["ram_usage"],
                metrics["disk_usage"],
            ),
        )


def get_metric_history():
    with connect() as connection:
        rows = connection.execute(
            """
            SELECT
                recorded_at,
                cpu_temperature,
                cpu_usage,
                ram_usage,
                disk_usage
            FROM system_metrics
            ORDER BY id DESC
            LIMIT ?
            """,
            (20,),
        ).fetchall()

    return [dict(row) for row in rows]


def get_metric_summary():
    with connect() as connection:
        row = connection.execute(
            """
            SELECT
                COUNT(*) AS sample_count,
                ROUND(AVG(cpu_temperature), 1) AS average_temperature,
                ROUND(MAX(cpu_temperature), 1) AS maximum_temperature,
                ROUND(AVG(cpu_usage), 1) AS average_cpu_usage
            FROM system_metrics
            """
        ).fetchone()

    return dict(row)
