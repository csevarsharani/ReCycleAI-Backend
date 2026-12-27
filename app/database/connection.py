from pymongo import MongoClient

from app.core.config import DATABASE_NAME, MONGO_URI

_client = None


def get_client() -> MongoClient:
    global _client
    if not MONGO_URI:
        raise RuntimeError("MONGO_URI is not configured.")
    if _client is None:
        _client = MongoClient(
            MONGO_URI,
            serverSelectionTimeoutMS=2000,
            connectTimeoutMS=2000,
            socketTimeoutMS=2000,
        )
    return _client


def get_database():
    return get_client()[DATABASE_NAME]


def database_status() -> dict:
    try:
        get_database().command("ping")
        return {"available": True, "message": "Connected"}
    except Exception:
        return {"available": False, "message": "Unavailable"}


def reset_connection_for_tests() -> None:
    global _client
    if _client is not None:
        _client.close()
    _client = None
