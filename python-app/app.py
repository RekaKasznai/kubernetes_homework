import os
import time
import socket
import logging
import requests
from concurrent.futures import ThreadPoolExecutor
from flask import Flask, jsonify, request

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
app = Flask(__name__)

APP_VERSION = os.getenv("APP_VERSION", "1.0")


def cpu_intensive_prime_calc(duration_seconds: float) -> int:
    """Prímszámok keresése a megadott másodpercig, hogy terhelje a CPU-t."""
    end_time = time.time() + duration_seconds
    count = 0
    num = 2
    while time.time() < end_time:
        is_prime = True
        for i in range(2, int(num ** 0.5) + 1):
            if num % i == 0:
                is_prime = False
                break
        if is_prime:
            count += 1
        num += 1
    return count


@app.route("/api/message", methods=["GET"])
def get_message():
    return jsonify({
        "message": "Hello from Python v2.0!",
        "application": "Kubernetes homework"
    })


@app.route("/api/info", methods=["GET"])
def get_info():
    return jsonify({
        "hostname": socket.gethostname(),
        "version": APP_VERSION
    })


@app.route("/api/compute", methods=["GET"])
def compute():
    try:
        seconds = float(request.args.get("seconds", 5))
    except ValueError:
        seconds = 5.0

    # Maximum 15 másodpercre korlátozzuk a leírás szerint
    seconds = max(0.1, min(seconds, 15.0))

    start_time = time.time()
    result = cpu_intensive_prime_calc(seconds)
    elapsed = round(time.time() - start_time, 2)

    return jsonify({
        "hostname": socket.gethostname(),
        "execution_time": elapsed,
        "calculation": "prime numbers",
        "result": result
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy"}), 200


def send_single_request(backend_url: str, compute_duration: float):
    target = f"{backend_url.rstrip('/')}/api/compute?seconds={compute_duration}"
    try:
        resp = requests.get(target, timeout=compute_duration + 10)
        logging.info(f"Status: {resp.status_code} | Response: {resp.json()}")
    except Exception as e:
        logging.error(f"Request failed: {e}")


def run_load_generator():
    backend_url = os.getenv("BACKEND_URL", "http://python-backend:8080")
    request_interval = float(os.getenv("REQUEST_INTERVAL", "1"))
    compute_duration = float(os.getenv("COMPUTE_DURATION", "5"))
    concurrent_requests = int(os.getenv("CONCURRENT_REQUESTS", "3"))

    logging.info(
        f"Starting load-generator -> URL: {backend_url}, "
        f"Interval: {request_interval}s, Duration: {compute_duration}s, "
        f"Concurrency: {concurrent_requests}"
    )

    with ThreadPoolExecutor(max_workers=concurrent_requests) as executor:
        while True:
            futures = [
                executor.submit(send_single_request, backend_url, compute_duration)
                for _ in range(concurrent_requests)
            ]
            for f in futures:
                f.result()
            time.sleep(request_interval)


if __name__ == "__main__":
    mode = os.getenv("APP_MODE", "server").lower()
    if mode == "load-generator":
        run_load_generator()
    else:
        app.run(host="0.0.0.0", port=5000)