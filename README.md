# PiMonitor

PiMonitor is a Raspberry Pi system-monitoring and computer-vision dashboard.
It collects live CPU temperature, CPU usage, memory usage, and disk usage,
streams an annotated camera feed, detects motion, and stores system metrics
in a local SQLite database.

## Data pipeline

1. `monitor.py` reads current Raspberry Pi system measurements.
2. `collector.py` records a sample every 30 seconds.
3. `database.py` inserts the measurements into one SQLite table.
4. Flask exposes live and historical data through JSON endpoints.
5. The API returns recent measurements and summary values calculated with SQL.

The generated database is stored at `data/pimonitor.db` and is intentionally
ignored by Git. The schema and SQL queries remain version-controlled in
`database.py`.

## API endpoints

- `GET /api/metrics` returns the current system measurements.
- `GET /api/motion` returns the current motion status.
- `GET /api/history` returns the 20 most recent stored measurements.
- `GET /api/summary` returns SQL aggregate statistics.
- `GET /video_feed` returns the annotated MJPEG camera stream.
