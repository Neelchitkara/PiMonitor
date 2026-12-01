from flask import Flask, render_template, jsonify, Response, request

from monitor import get_system_metrics
from camera import generate_frames, get_motion_status
from collector import MetricCollector
from database import (
    get_metric_history,
    get_metric_summary,
    get_motion_events,
    init_database,
)

app = Flask(__name__)
init_database()
metric_collector = MetricCollector(interval_seconds=30)


@app.route("/")
def home():
    metrics = get_system_metrics()
    return render_template("index.html", metrics=metrics)


@app.route("/api/metrics")
def metrics_api():
    return jsonify(get_system_metrics())


@app.route("/video_feed")
def video_feed():
    return Response(
        generate_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )

@app.route("/api/motion")
def motion_api():
    return jsonify(get_motion_status())


def bounded_integer_query(name, default, minimum, maximum):
    value = request.args.get(name, default=default, type=int)
    return max(minimum, min(value, maximum))


@app.route("/api/history")
def history_api():
    minutes = bounded_integer_query("minutes", 60, 5, 1440)
    return jsonify({
        "minutes": minutes,
        "metrics": get_metric_history(minutes=minutes),
    })


@app.route("/api/summary")
def summary_api():
    minutes = bounded_integer_query("minutes", 1440, 5, 10080)
    return jsonify({
        "minutes": minutes,
        **get_metric_summary(minutes=minutes),
    })


@app.route("/api/motion-events")
def motion_events_api():
    limit = bounded_integer_query("limit", 10, 1, 100)
    return jsonify({
        "events": get_motion_events(limit=limit),
    })

if __name__ == "__main__":
    metric_collector.start()

    try:
        app.run(
            host="0.0.0.0",
            port=5000,
            debug=True,
            use_reloader=False
        )
    finally:
        metric_collector.stop()
