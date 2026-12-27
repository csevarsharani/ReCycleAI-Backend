import re


def sanitize_filename(filename: str | None) -> str:
    value = (filename or "upload").replace("\\", "/").rsplit("/", 1)[-1]
    value = re.sub(r"[^A-Za-z0-9_.-]", "_", value)
    return value[:200] or "upload"
