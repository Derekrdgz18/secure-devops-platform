from time import perf_counter

from flask import Flask, jsonify, request, g, Response
from prometheus_client import (
    CollectorRegistry,
    Counter,
    Histogram,
    generate_latest,
    CONTENT_TYPE_LATEST,
)

app = Flask(__name__)

METRICS_REGISTRY = CollectorRegistry()

HTTP_REQUESTS = Counter(
    "secure_devops_http_requests_total",
    "Total HTTP requests",
    ["method", "route", "status"],
    registry=METRICS_REGISTRY,
)

HTTP_LATENCY = Histogram(
    "secure_devops_http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "route"],
    registry=METRICS_REGISTRY,
)


@app.before_request
def start_timer():
    g.request_start = perf_counter()


@app.after_request
def record_metrics(response):
    if request.endpoint in {"health", "metrics"}:
        return response

    duration = perf_counter() - g.request_start

    route = (
        request.url_rule.rule
        if request.url_rule
        else "unmatched"
    )

    method = (
        request.method
        if request.method in {
            "GET", "POST", "PUT", "PATCH",
            "DELETE", "HEAD", "OPTIONS"
        }
        else "OTHER"
    )

    HTTP_REQUESTS.labels(
        method=method,
        route=route,
        status=str(response.status_code),
    ).inc()

    HTTP_LATENCY.labels(
        method=method,
        route=route,
    ).observe(duration)

    return response


@app.route("/metrics")
def metrics():
    return Response(
        generate_latest(METRICS_REGISTRY),
        content_type=CONTENT_TYPE_LATEST,
    )


@app.route("/")
def home():
    return jsonify({
        "application": "Secure DevOps Platform",
        "version": "1.0.0"
    })


@app.route("/health")
def health():
    return jsonify({
        "status": "healthy"
    }), 200


@app.route("/assets")
def assets():
    return jsonify([
        {
            "id": "ec2-001",
            "type": "EC2",
            "status": "running"
        },
        {
            "id": "rds-001",
            "type": "RDS",
            "status": "available"
        },
        {
            "id": "k8s-001",
            "type": "Kubernetes",
            "status": "healthy"
        }
    ])