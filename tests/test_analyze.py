from io import BytesIO

from PIL import Image
from fastapi.testclient import TestClient

from app.api.endpoints import analyze
from app.main import app
from app.ml.classifier import InferenceError
from app.ml.model_loader import ModelNotReadyError

client = TestClient(app)


def png_bytes() -> bytes:
    stream = BytesIO()
    Image.new("RGB", (20, 20), "white").save(stream, format="PNG")
    return stream.getvalue()


def test_valid_upload_uses_mocked_analysis(monkeypatch):
    monkeypatch.setattr(
        analyze,
        "analyze_image",
        lambda data, filename: {
            "success": True,
            "prediction": {"category": "plastic", "confidence": 0.9},
            "recycling": {"instructions": [], "disposal": "", "environmental_impact": ""},
            "analysis_id": "mock-id",
        },
    )
    response = client.post(
        "/api/v1/analyze",
        files={"image": ("item.png", png_bytes(), "image/png")},
    )
    assert response.status_code == 200
    assert response.json()["prediction"]["category"] == "plastic"


def test_invalid_upload_is_rejected():
    response = client.post(
        "/api/v1/analyze",
        files={"image": ("bad.png", b"bad", "image/png")},
    )
    assert response.status_code == 400


def test_model_unavailable_returns_503(monkeypatch):
    def unavailable(*args):
        raise ModelNotReadyError("not ready")

    monkeypatch.setattr(analyze, "analyze_image", unavailable)
    response = client.post(
        "/api/v1/analyze",
        files={"image": ("item.png", png_bytes(), "image/png")},
    )
    assert response.status_code == 503
    assert "not ready" in response.json()["error"]["message"].lower()


def test_inference_failure_returns_503(monkeypatch):
    def failed(*args):
        raise InferenceError("inference failed")

    monkeypatch.setattr(analyze, "analyze_image", failed)
    response = client.post(
        "/api/v1/analyze",
        files={"image": ("item.png", png_bytes(), "image/png")},
    )
    assert response.status_code == 503
    assert "inference" in response.json()["error"]["message"].lower()
