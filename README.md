# PiMonitor

PiMonitor is a Raspberry Pi system-monitoring and computer-vision dashboard.
It collects live CPU temperature, CPU usage, memory usage, and disk usage;
streams an annotated camera feed; detects motion; and stores historical data
in a local SQLite database.

## Data pipeline

1. `monitor.py` reads current Raspberry Pi system measurements.
2. `collector.py` records a sample every 30 seconds.
3. `database.py` stores measurements and motion events in SQLite.
4. Flask exposes live and historical data through JSON endpoints.
5. The browser dashboard polls those endpoints and draws a temperature trend.

The generated database is stored at `data/pimonitor.db` and is intentionally
ignored by Git. The schema and SQL queries remain version-controlled in
`database.py`.

## API endpoints

- `GET /api/metrics` returns the current system measurements.
- `GET /api/motion` returns the current motion status.
- `GET /api/history?minutes=60` returns stored measurements.
- `GET /api/summary?minutes=1440` returns SQL aggregate statistics.
- `GET /api/motion-events?limit=10` returns recent motion events.
- `GET /video_feed` returns the annotated MJPEG camera stream.
