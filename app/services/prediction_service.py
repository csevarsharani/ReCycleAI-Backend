from app.ml.classifier import classify
from app.ml.preprocessing import preprocess_batch


def predict(data: bytes) -> dict:
    tensor = preprocess_batch(data)
    category, confidence = classify(tensor)
    return {"category": category.lower(), "confidence": confidence}
