
import os
import time
import socket
from flask import Flask, render_template, jsonify, request
import psutil

app = Flask(__name__)

# Application configuration
APP_NAME = "Auto Scaling Cloud Application"
START_TIME = time.time()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "application": APP_NAME
    }), 200


@app.route("/api/status")
def api_status():
    return jsonify({
        "application": APP_NAME,
        "status": "Running",
        "hostname": socket.gethostname(),
        "pod_name": os.getenv("POD_NAME", socket.gethostname()),
        "cpu_usage": psutil.cpu_percent(interval=0.2),
        "memory_usage": psutil.virtual_memory().percent,
        "uptime": round(time.time() - START_TIME, 2),
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
    })


@app.route("/work")
def generate_work():
    # Generate controlled CPU workload for scaling experiments
    try:
        duration = min(max(float(request.args.get("seconds", 2)), 0.1), 5)
    except ValueError:
        return jsonify({"error": "Invalid seconds value"}), 400

    end_time = time.perf_counter() + duration
    number = 0

    while time.perf_counter() < end_time:
        number += 1

    return jsonify({
        "message": "CPU workload completed",
        "duration_seconds": duration,
        "iterations": number,
        "hostname": socket.gethostname()
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
