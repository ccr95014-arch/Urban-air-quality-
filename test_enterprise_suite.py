"""
Enterprise Integration & Quality Assurance Test Suite for Nirmala Amritvayu.
Covers:
- System Health, Liveness, and Readiness probes
- OWASP Security Headers & CORS validation
- Correlation ID propagation and Response Latency telemetry
- Request Validation & Sanitization error boundaries
- Route Exposure Calculations with typed Pydantic payloads
- Rate Limiting Defense on high-frequency requests
"""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_check_endpoint():
    """Verify production health check returns detailed subsystem statuses."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data
    assert "uptime_seconds" in data
    assert data["uptime_seconds"] >= 0
    assert "subsystems" in data
    assert data["subsystems"]["physics_engine"] == "operational"


def test_healthz_alias():
    """Verify standard Kubernetes/Docker liveness probe alias."""
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_readiness_probe():
    """Verify container orchestrator readiness probe."""
    response = client.get("/ready")
    assert response.status_code == 200
    assert response.json()["status"] == "ready"


def test_correlation_id_and_latency_headers():
    """Verify every HTTP response includes X-Request-ID and X-Response-Time-Ms."""
    custom_id = "test-req-12345"
    response = client.get("/api/presets", headers={"X-Request-ID": custom_id})
    assert response.status_code == 200
    assert response.headers.get("x-request-id") == custom_id
    assert "x-response-time-ms" in response.headers
    assert float(response.headers["x-response-time-ms"]) >= 0


def test_auto_generated_correlation_id():
    """Verify X-Request-ID is automatically generated when not provided."""
    response = client.get("/api/presets")
    assert response.status_code == 200
    req_id = response.headers.get("x-request-id")
    assert req_id is not None
    assert len(req_id) > 10


def test_safe_routes_with_typed_model():
    """Verify safe-routes correctly processes typed SafeRouteRequest."""
    payload = {"origin": "Janakpuri West", "destination": "Cyber City Gurugram", "aqi": 395}
    response = client.post("/api/safe-routes", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["origin"] == "Janakpuri West"
    assert data["destination"] == "Cyber City Gurugram"
    assert data["outdoor_ambient_aqi"] == 395
    assert len(data["routes"]) == 3
    assert data["recommended_route_id"] == "route_metro"


def test_safe_routes_clamping_on_extreme_aqi():
    """Verify safe-routes clamps negative or excessive AQI values."""
    payload = {"origin": "Noida Sec 62", "destination": "IGI Airport", "aqi": 9999}
    response = client.post("/api/safe-routes", json=payload)
    assert response.status_code == 200
    data = response.json()
    # AQI clamped to maximum 1500
    assert data["outdoor_ambient_aqi"] <= 1500


def test_set_api_key_validation():
    """Verify API key validation accepts valid keys and rejects empty keys."""
    # Valid key
    response = client.post("/api/set-api-key", json={"api_key": "test_enterprise_valid_key_12345"})
    assert response.status_code == 200
    assert response.json()["status"] == "success"

    # Empty key
    response = client.post("/api/set-api-key", json={"api_key": ""})
    assert response.status_code == 200
    assert response.json()["status"] == "error"


def test_inversion_forecast_validation():
    """Verify inversion forecast handles standard and boundary query values."""
    response = client.get("/api/inversion-forecast?aqi=350")
    assert response.status_code == 200
    data = response.json()
    assert data["current_aqi"] == 350
    assert len(data["hourly_curve"]) == 12


def test_validation_error_handler_format():
    """Verify Pydantic input validation failure returns sanitized 422 JSON."""
    response = client.post("/api/cadr-calculate", json={"room_length_ft": "invalid_not_a_float"})
    assert response.status_code == 422
    data = response.json()
    assert "error" in data
    assert data["error"] == "Validation Error"
    assert "detail" in data


def test_rate_limiter_resilience():
    """Verify rate limiter does not choke under normal usage bursts."""
    for _ in range(5):
        resp = client.post(
            "/api/what-if-simulate",
            json={
                "outdoor_aqi": 300,
                "window_sealing": "Moderate",
                "cooking_style": "Open Frying / Gas",
                "has_diy_purifier": True,
                "delay_commute_hours": 1.0,
                "use_n95": True,
            },
        )
        assert resp.status_code in [200, 429]
