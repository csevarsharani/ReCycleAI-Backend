from io import BytesIO

from fastapi import HTTPException
from PIL import Image, UnidentifiedImageError

from app.core.config import MAX_BYTES

SUPPORTED_FORMATS = {"JPEG", "PNG", "WEBP"}


def validate(content_type: str | None, data: bytes) -> None:
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "The image must be 10 MB or smaller.")
    if content_type not in {"image/jpeg", "image/png", "image/webp"}:
        raise HTTPException(415, "Use a JPG, JPEG, PNG or WEBP image.")
    try:
        with Image.open(BytesIO(data)) as image:
            image.verify()
            if image.format not in SUPPORTED_FORMATS:
                raise HTTPException(415, "Use a JPG, JPEG, PNG or WEBP image.")
    except HTTPException:
        raise
    except (
        UnidentifiedImageError,
        Image.DecompressionBombError,
        OSError,
        SyntaxError,
        ValueError,
    ):
        raise HTTPException(400, "The file is not a valid image.")
