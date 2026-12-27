from fastapi import APIRouter, File, HTTPException, UploadFile
from starlette.concurrency import run_in_threadpool

from app.core.config import MAX_BYTES
from app.ml.classifier import InferenceError
from app.ml.model_loader import ModelNotReadyError
from app.services.analysis_service import analyze_image
from app.utils.file_utils import safe_filename
from app.utils.image_validator import validate

router = APIRouter()


@router.post("/analyze")
async def analyze(image: UploadFile = File(...)):
    data = await image.read(MAX_BYTES + 1)
    validate(image.content_type, data)
    try:
        return await run_in_threadpool(analyze_image, data, safe_filename(image.filename))
    except ModelNotReadyError:
        raise HTTPException(503, "The trained classifier is not ready.")
    except InferenceError:
        raise HTTPException(503, "The classifier inference failed.")
    except ValueError:
        raise HTTPException(400, "The uploaded image could not be processed.")
    except RuntimeError:
        raise HTTPException(503, "The analysis could not be saved.")
