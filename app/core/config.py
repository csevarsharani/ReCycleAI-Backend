import json
import os
from pathlib import Path

from dotenv import load_dotenv

SERVER_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(SERVER_ROOT / ".env")


def _csv(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


def _json_origins(value: str) -> list[str]:
    try:
        parsed = json.loads(value)
        return [str(item).strip() for item in parsed if str(item).strip()]
    except (json.JSONDecodeError, TypeError):
        return []


def _positive_int(name: str, default: int) -> int:
    value = int(os.getenv(name, str(default)))
    if value <= 0:
        raise ValueError(f"{name} must be greater than zero")
    return value


def _positive_float(name: str, default: float) -> float:
    value = float(os.getenv(name, str(default)))
    if value <= 0:
        raise ValueError(f"{name} must be greater than zero")
    return value


def _server_path(value: str | Path) -> Path:
    path = Path(value)
    return path if path.is_absolute() else SERVER_ROOT / path


APP_ENV = os.getenv("APP_ENV", "development")
APP_HOST = os.getenv("APP_HOST", "127.0.0.1")
APP_PORT = int(os.getenv("APP_PORT", "8000"))
CLIENT_ORIGINS = _json_origins(os.getenv("CLIENT_ORIGINS", ""))
if not CLIENT_ORIGINS:
    CLIENT_ORIGINS = _csv(os.getenv("CORS_ORIGINS", ""))
CLIENT_ORIGINS.extend([
    "http://localhost:5173",
    "https://re-cycle-ai-frontend.vercel.app",
])
CLIENT_ORIGINS = list(dict.fromkeys(CLIENT_ORIGINS))
if "*" in CLIENT_ORIGINS:
    raise ValueError("Wildcard CORS origins are not allowed with credentials")

MONGO_URI = os.getenv("MONGO_URI") or os.getenv("MONGODB_URI", "")
DATABASE_NAME = os.getenv("DATABASE_NAME", "recycleai")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
MODEL_PATH = _server_path(
    os.getenv("MODEL_PATH", SERVER_ROOT / "models" / "waste_classifier.keras")
)
CLASS_LABELS_PATH = _server_path(
    os.getenv("CLASS_LABELS_PATH", SERVER_ROOT / "models" / "class_labels.json")
)
MAX_UPLOAD_SIZE_MB = _positive_int("MAX_UPLOAD_SIZE_MB", 10)
MAX_BYTES = MAX_UPLOAD_SIZE_MB * 1024 * 1024
MODEL_INPUT_SIZE = _positive_int("MODEL_INPUT_SIZE", 224)
MAX_IMAGE_DIMENSION = _positive_int("MAX_IMAGE_DIMENSION", 12000)
MAX_IMAGE_PIXELS = _positive_int("MAX_IMAGE_PIXELS", 50000000)
GEMINI_TIMEOUT_SECONDS = _positive_float("GEMINI_TIMEOUT_SECONDS", 15)

