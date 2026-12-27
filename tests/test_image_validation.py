from io import BytesIO

from PIL import Image

from app.core.config import MAX_BYTES
from app.utils.image_validator import validate


def png_bytes() -> bytes:
    stream = BytesIO()
    Image.new("RGB", (20, 20), "white").save(stream, format="PNG")
    return stream.getvalue()


def test_valid_png_passes():
    validate("image/png", png_bytes())


def test_invalid_image_is_rejected():
    from fastapi import HTTPException

    try:
        validate("image/png", b"not an image")
    except HTTPException as exc:
        assert exc.status_code == 400
    else:
        raise AssertionError("Invalid image was accepted")


def test_oversized_image_is_rejected():
    from fastapi import HTTPException

    try:
        validate("image/png", b"x" * (MAX_BYTES + 1))
    except HTTPException as exc:
        assert exc.status_code == 413
    else:
        raise AssertionError("Oversized image was accepted")


def test_unsupported_type_is_rejected():
    from fastapi import HTTPException

    try:
        validate("text/plain", png_bytes())
    except HTTPException as exc:
        assert exc.status_code == 415
    else:
        raise AssertionError("Unsupported image type was accepted")
