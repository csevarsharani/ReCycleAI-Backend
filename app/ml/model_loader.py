import tensorflow as tf
import keras
import h5py
import numpy as np
import json
import logging
import threading
from pathlib import Path

from app.core.config import CLASS_LABELS_PATH, MODEL_PATH
from app.ml.labels import SUPPORTED_CATEGORIES

logger = logging.getLogger(__name__)

_model = None
_labels = None
_lock = threading.Lock()


class ModelNotReadyError(RuntimeError):
    pass


def _load_labels(path: Path) -> list[str]:
    if not path.is_file():
        raise ModelNotReadyError(f"Class labels are unavailable: {path.name}")
    try:
        labels = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ModelNotReadyError("Class labels could not be read.") from exc
    if not isinstance(labels, list) or not labels:
        raise ModelNotReadyError("Class labels are invalid.")
    if labels != SUPPORTED_CATEGORIES:
        raise ModelNotReadyError("Class labels do not match supported categories.")
    return labels


def load_model() -> tuple[object, list[str]]:
    global _model, _labels
    if _model is not None and _labels is not None:
        return _model, _labels
    with _lock:
        if _model is not None and _labels is not None:
            return _model, _labels
        _model = None
        _labels = None
        if not MODEL_PATH.is_file():
            raise ModelNotReadyError(f"Trained model is unavailable: {MODEL_PATH.name}")
        try:
            from tensorflow.keras.models import load_model as keras_load_model
            
            print(
                f"RUNTIME VERSIONS | TensorFlow={tf.__version__} "
                f"| Keras={keras.__version__} "
                f"| h5py={h5py.__version__} "
                f"| NumPy={np.__version__}",
                flush=True,
            )

            loaded_model = keras_load_model(MODEL_PATH)

            loaded_model = keras_load_model(MODEL_PATH)
            loaded_labels = _load_labels(CLASS_LABELS_PATH)
        except ModelNotReadyError:
            raise
        except Exception as exc:
            logger.exception("Failed to load the trained model.")
            raise ModelNotReadyError("The trained model could not be loaded.") from exc
        _model = loaded_model
        _labels = loaded_labels
        return _model, _labels


def model_status() -> dict:
    model_file_available = MODEL_PATH.is_file()
    labels_file_available = CLASS_LABELS_PATH.is_file()
    loaded = _model is not None and _labels is not None
    return {
        "model_loaded": loaded,
        "model_file_available": model_file_available,
        "labels_file_available": labels_file_available,
        "model_path": MODEL_PATH.name,
        "supported_categories": SUPPORTED_CATEGORIES,
    }


def reset_model_for_tests() -> None:
    global _model, _labels
    with _lock:
        _model = None
        _labels = None
