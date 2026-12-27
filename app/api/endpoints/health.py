from fastapi import APIRouter

from app.core.config import MODEL_INPUT_SIZE
from app.database.connection import database_status
from app.ml.labels import SUPPORTED_CATEGORIES
from app.ml.model_loader import model_status

router = APIRouter()


@router.get("/health")
def health():
    database = database_status()
    model = model_status()
    return {
        "success": True,
        "status": "ok",
        "server": "ok",
        "database": database,
        "model": model,
    }


@router.get("/model/status")
def model_state():
    return {
        "success": True,
        "model": model_status(),
        "supported_categories": SUPPORTED_CATEGORIES,
        "input_image_dimensions": [MODEL_INPUT_SIZE, MODEL_INPUT_SIZE],
    }
