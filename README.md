# PiMonitor

PiMonitor is a Raspberry Pi project I made to monitor the Pi’s performance and detect motion through a live camera feed.

The main idea was to have one dashboard where I could check the system information, view the camera, and see whether motion was being detected. I later added SQLite so the measurements could be saved instead of only being shown live.

## What’s included

- Live CPU temperature, CPU usage, memory usage, and disk usage
- A camera stream using the Raspberry Pi NoIR Camera V2
- Motion detection using OpenCV
- Boxes drawn around movement in the camera feed
- A motion status API
- SQLite storage for system measurements
- Recent measurement history and basic SQL summaries
- A Flask dashboard and JSON API endpoints

## How it works

`monitor.py` reads the current system information from the Raspberry Pi.

`collector.py` collects those measurements every 30 seconds, and `database.py` saves them to a local SQLite database.

The camera feed is handled by `camera.py`, while `motion.py` uses OpenCV to compare frames and find movement. Flask connects everything through the dashboard and API endpoints in `app.py`.

The SQLite database is created automatically at:

```text
data/pimonitor.db
```

The database file is ignored by Git, but the table and SQL queries are kept in `database.py`.

## API endpoints

- `GET /api/metrics` — returns the current system measurements
- `GET /api/motion` — returns the current motion-detection status
- `GET /api/history` — returns the 20 most recent saved measurements
- `GET /api/summary` — returns a summary of the stored data using SQL
- `GET /video_feed` — returns the camera stream with motion annotations

## Requirements

The main Python packages in `requirements.txt` are Flask and psutil.

SQLite does not need to be installed separately because Python already includes it through the `sqlite3` module.

Picamera2 and OpenCV can be installed through Raspberry Pi OS:

```bash
sudo apt update
sudo apt install python3-picamera2 python3-opencv
```

The remaining Python packages can be installed with:

```bash
python3 -m pip install -r requirements.txt
```

## Running the project

Start PiMonitor with:

```bash
python3 app.py
```

The dashboard can then be opened at:

```text
http://YOUR_PI_IP:5000
```
