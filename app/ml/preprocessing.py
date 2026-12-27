from io import BytesIO

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

from app.core.config import MAX_IMAGE_DIMENSION, MAX_IMAGE_PIXELS, MODEL_INPUT_SIZE


def decode_image(data: bytes) -> Image.Image:
    try:
        with Image.open(BytesIO(data)) as image:
            image.load()
            if image.format not in {"JPEG", "PNG", "WEBP"}:
                raise ValueError("Unsupported image format")
            width, height = image.size
            if (
                width < 1
                or height < 1
                or width > MAX_IMAGE_DIMENSION
                or height > MAX_IMAGE_DIMENSION
                or width * height > MAX_IMAGE_PIXELS
            ):
                raise ValueError("Image dimensions exceed the allowed limits")
            return ImageOps.exif_transpose(image).convert("RGB")
    except (
        UnidentifiedImageError,
        Image.DecompressionBombError,
        OSError,
        SyntaxError,
        ValueError,
    ) as exc:
        raise ValueError("The file is not a valid supported image.") from exc


def preprocess(data: bytes, input_size: int = MODEL_INPUT_SIZE) -> np.ndarray:
    image = decode_image(data)
    image = image.resize((input_size, input_size), Image.Resampling.LANCZOS)
    array = np.asarray(image, dtype=np.float32)
    return array

def preprocess_batch(data: bytes, input_size: int = MODEL_INPUT_SIZE) -> np.ndarray:
    return np.expand_dims(preprocess(data, input_size), axis=0)
