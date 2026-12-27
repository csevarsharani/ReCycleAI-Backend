from fastapi.testclient import TestClient

from app.api.endpoints import health
from app.main import app

client = TestClient(app)


def test_health_reports_server_database_and_model(monkeypatch):
    monkeypatch.setattr(health, "database_status", lambda: {"available": False, "message": "Unavailable"})
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["database"]["available"] is False
    assert "model" in body


def test_model_status_returns_supported_categories():
    response = client.get("/api/v1/model/status")
    assert response.status_code == 200
    body = response.json()
    assert body["supported_categories"] == [
        "plastic",
        "paper",
        "cardboard",
        "glass",
        "metal",
        "organic",
        "trash",
    ]
    assert body["input_image_dimensions"] == [224, 224]


def test_favicon_returns_svg():
    response = client.get("/favicon.ico")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("image/svg+xml")
