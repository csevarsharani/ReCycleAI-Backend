from fastapi.testclient import TestClient

from app.api.endpoints import history
from app.main import app

client = TestClient(app)


def test_history_retrieval(monkeypatch):
    monkeypatch.setattr(
        history.analysis_repository,
        "get_history",
        lambda page, limit, category, search: {
            "items": [],
            "page": page,
            "limit": limit,
            "total": 0,
        },
    )
    response = client.get("/api/v1/history?page=1&limit=20")
    assert response.status_code == 200
    assert response.json()["items"] == []


def test_missing_analysis_id(monkeypatch):
    monkeypatch.setattr(history.analysis_repository, "get_analysis", lambda id: None)
    response = client.get("/api/v1/history/not-found")
    assert response.status_code == 404


def test_unknown_category_filter_is_rejected():
    response = client.get("/api/v1/history?category=unknown")
    assert response.status_code == 422
