import threading
import time

from database import record_system_metrics
from monitor import get_system_metrics


def collect_metrics():
    while True:
        record_system_metrics(get_system_metrics())
        time.sleep(30)


def start_metric_collector():
    thread = threading.Thread(target=collect_metrics, daemon=True)
    thread.start()
