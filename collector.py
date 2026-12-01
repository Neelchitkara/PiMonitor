import logging
import threading
import time

from database import record_system_metrics
from monitor import get_system_metrics


LOGGER = logging.getLogger(__name__)


class MetricCollector:
    def __init__(self, interval_seconds=30):
        self.interval_seconds = interval_seconds
        self._stop_event = threading.Event()
        self._thread = None

    def start(self):
        if self._thread and self._thread.is_alive():
            return

        self._stop_event.clear()
        self._thread = threading.Thread(
            target=self._run,
            name="metric-collector",
            daemon=True,
        )
        self._thread.start()

    def stop(self):
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=self.interval_seconds + 2)

    def _run(self):
        while not self._stop_event.is_set():
            started_at = time.monotonic()

            try:
                record_system_metrics(get_system_metrics())
            except Exception:
                LOGGER.exception("Could not record system metrics")

            elapsed = time.monotonic() - started_at
            wait_time = max(0, self.interval_seconds - elapsed)
            self._stop_event.wait(wait_time)
