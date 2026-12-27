from app.core.security import sanitize_filename


def safe_filename(filename: str | None) -> str:
    return sanitize_filename(filename)
