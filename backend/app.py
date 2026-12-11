import os
import socket
from flask import Flask, jsonify
import redis

app = Flask(__name__)

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
APP_ENV = os.getenv("APP_ENV", "local")
APP_VERSION = os.getenv("APP_VERSION", "v1.0.0")

redis_client = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    decode_responses=True,
    socket_connect_timeout=2
)

@app.route("/healthz", methods=["GET"])
def healthz():
    """Liveness probe: confirms the Python process is alive."""
    return jsonify({"status": "alive"}), 200

@app.route("/readyz", methods=["GET"])
def readyz():
    """Readiness probe: confirms Redis dependency is reachable."""
    try:
        redis_client.ping()
        return jsonify({"status": "ready", "redis": "connected"}), 200
    except redis.RedisError as err:
        return jsonify({"status": "not_ready", "error": str(err)}), 503

@app.route("/api/info", methods=["GET"])
def info():
    """Main business endpoint: increments hit counter in Redis and returns pod metadata."""
    try:
        visits = redis_client.incr("page_visits")
        redis_status = "connected"
    except redis.RedisError:
        visits = -1
        redis_status = "disconnected"

    return jsonify({
        "service": "backend-api",
        "version": APP_VERSION,
        "environment": APP_ENV,
        "pod_hostname": socket.gethostname(),
        "redis_status": redis_status,
        "total_visits": visits
    }), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
