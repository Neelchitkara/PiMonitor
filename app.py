from flask import Flask, render_template, jsonify, Response

from monitor import get_system_metrics
from camera import generate_frames, get_motion_status
from collector import start_metric_collector
from database import (
    get_metric_history,
    get_metric_summary,
    init_database,
)

app = Flask(__name__)
init_database()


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


@app.route("/api/history")
def history_api():
    return jsonify(get_metric_history())


@app.route("/api/summary")
def summary_api():
    return jsonify(get_metric_summary())

if __name__ == "__main__":
    start_metric_collector()
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True,
        use_reloader=False
    )
