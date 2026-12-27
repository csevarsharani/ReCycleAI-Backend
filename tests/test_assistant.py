from fastapi.testclient import TestClient

from app.main import app
from app.services import gemini_service

client = TestClient(app)


def test_assistant_fallback_without_key(monkeypatch):
    monkeypatch.setattr(gemini_service, "GEMINI_API_KEY", "")
    response = client.post(
        "/api/v1/assistant",
        json={"category": "plastic", "question": "How should I recycle it?"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["fallback"] is True


def test_assistant_rejects_unknown_category():
    response = client.post(
        "/api/v1/assistant",
        json={"category": "unknown", "question": "How should I recycle it?"},
    )
    assert response.status_code == 422
