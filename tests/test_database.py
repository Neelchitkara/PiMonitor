from datetime import datetime, timedelta, timezone
from pathlib import Path
import tempfile
import unittest

from database import (
    get_metric_history,
    get_metric_summary,
    get_motion_events,
    init_database,
    record_motion_event,
    record_system_metrics,
)


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.database_path = (
            Path(self.temporary_directory.name) / "test-pimonitor.db"
        )
        init_database(self.database_path)

    def tearDown(self):
        self.temporary_directory.cleanup()

    def test_records_and_summarizes_system_metrics(self):
        now = datetime.now(timezone.utc)
        samples = [
            {
                "temperature": 40.0,
                "cpu_usage": 20.0,
                "ram_usage": 30.0,
                "disk_usage": 10.0,
            },
            {
                "temperature": 44.0,
                "cpu_usage": 60.0,
                "ram_usage": 34.0,
                "disk_usage": 11.0,
            },
        ]

        for index, sample in enumerate(samples):
            record_system_metrics(
                sample,
                recorded_at=(
                    now - timedelta(minutes=2 - index)
                ).isoformat(timespec="seconds"),
                database_path=self.database_path,
            )

        history = get_metric_history(
            minutes=10,
            database_path=self.database_path,
        )
        summary = get_metric_summary(
            minutes=10,
            database_path=self.database_path,
        )

        self.assertEqual(len(history), 2)
        self.assertLess(history[0]["recorded_at"], history[1]["recorded_at"])
        self.assertEqual(summary["sample_count"], 2)
        self.assertEqual(summary["average_temperature"], 42.0)
        self.assertEqual(summary["maximum_temperature"], 44.0)
        self.assertEqual(summary["average_cpu_usage"], 40.0)

    def test_history_limit_returns_most_recent_samples(self):
        now = datetime.now(timezone.utc)

        for index in range(3):
            record_system_metrics(
                {
                    "temperature": 40.0 + index,
                    "cpu_usage": 10.0,
                    "ram_usage": 20.0,
                    "disk_usage": 30.0,
                },
                recorded_at=(
                    now - timedelta(minutes=3 - index)
                ).isoformat(timespec="seconds"),
                database_path=self.database_path,
            )

        history = get_metric_history(
            minutes=10,
            limit=2,
            database_path=self.database_path,
        )

        self.assertEqual(
            [row["cpu_temperature"] for row in history],
            [41.0, 42.0],
        )

    def test_records_motion_events_newest_first(self):
        now = datetime.now(timezone.utc)
        record_motion_event(
            1,
            detected_at=(now - timedelta(minutes=1)).isoformat(
                timespec="seconds"
            ),
            database_path=self.database_path,
        )
        record_motion_event(
            3,
            detected_at=now.isoformat(timespec="seconds"),
            database_path=self.database_path,
        )

        events = get_motion_events(
            limit=10,
            database_path=self.database_path,
        )

        self.assertEqual([event["region_count"] for event in events], [3, 1])


if __name__ == "__main__":
    unittest.main()
