import threading

import numpy as np

from app.ml.model_loader import ModelNotReadyError, load_model

_inference_lock = threading.Lock()


class InferenceError(RuntimeError):
    pass


def classify(tensor: np.ndarray) -> tuple[str, float]:
    try:
        model, labels = load_model()
        with _inference_lock:
            probabilities = model.predict(tensor, verbose=0)
        values = np.asarray(probabilities).reshape(-1)
        if values.size != len(labels):
            raise RuntimeError("Model output does not match class labels.")
        index = int(np.argmax(values))
        confidence = float(values[index])
        if not np.isfinite(confidence):
            raise RuntimeError("Model returned a non-finite confidence.")
        return labels[index], confidence
    except ModelNotReadyError:
        raise
    except Exception as exc:
        raise InferenceError("Image classification failed.") from exc
