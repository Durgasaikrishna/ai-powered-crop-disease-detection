"""Tests for /api/health, root endpoint, and CORS headers."""

from __future__ import annotations

from fastapi.testclient import TestClient


def test_root_endpoint(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    payload = response.json()
    assert payload["health_url"] == "/api/health"


def test_health_reports_model_not_ready_when_untrained(client: TestClient) -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["database_ready"] is True
    assert data["model_ready"] is False
    assert data["framework"] == "tensorflow"
    assert "not trained" in data["message"].lower()


def test_cors_headers_allow_react_frontend(client: TestClient) -> None:
    response = client.options(
        "/api/health",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == "http://localhost:5173"
