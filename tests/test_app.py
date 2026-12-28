
from app import app, METRICS_REGISTRY


def test_home():
    response = app.test_client().get("/")
    assert response.status_code == 200
    assert response.get_json()["version"] == "1.0.0"


def test_health():
    response = app.test_client().get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "healthy"


def test_assets():
    response = app.test_client().get("/assets")
    assert response.status_code == 200
    assert len(response.get_json()) == 3


def test_metrics_endpoint():
    client = app.test_client()
    client.get("/assets")

    response = client.get("/metrics")

    assert response.status_code == 200
    assert response.mimetype == "text/plain"
    assert b"secure_devops_http_requests_total" in response.data
    assert b"secure_devops_http_request_duration_seconds" in response.data


def test_request_counter():
    labels = {
        "method": "GET",
        "route": "/assets",
        "status": "200",
    }

    before = METRICS_REGISTRY.get_sample_value(
        "secure_devops_http_requests_total", labels
    ) or 0

    app.test_client().get("/assets")

    after = METRICS_REGISTRY.get_sample_value(
        "secure_devops_http_requests_total", labels
    )

    assert after == before + 1


def test_error_metrics():
    response = app.test_client().get("/nonexistent")

    assert response.status_code == 404

    count = METRICS_REGISTRY.get_sample_value(
        "secure_devops_http_requests_total",
        {
            "method": "GET",
            "route": "unmatched",
            "status": "404",
        },
    )

    assert count is not None
    assert count >= 1


def test_monitoring_endpoints_excluded():
    client = app.test_client()

    for route in ["/health", "/metrics"]:
        client.get(route)

        count = METRICS_REGISTRY.get_sample_value(
            "secure_devops_http_requests_total",
            {
                "method": "GET",
                "route": route,
                "status": "200",
            },
        )

        assert count is None
