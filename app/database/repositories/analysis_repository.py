from datetime import datetime, timezone
import re

from bson import ObjectId
from pymongo.errors import PyMongoError

from app.database.connection import get_database
from app.ml.labels import SUPPORTED_CATEGORIES


def _serialize(document: dict) -> dict:
    result = dict(document)
    result["id"] = str(result.pop("_id"))
    result["timestamp"] = result["timestamp"].isoformat()
    return result


def save_analysis(record: dict) -> str:
    try:
        document = dict(record)
        document["timestamp"] = datetime.now(timezone.utc)
        inserted = get_database()["analyses"].insert_one(document)
        return str(inserted.inserted_id)
    except (PyMongoError, RuntimeError) as exc:
        raise RuntimeError("Analysis could not be saved to MongoDB.") from exc


def get_history(
    page: int = 1,
    limit: int = 20,
    category: str | None = None,
    search: str | None = None,
) -> dict:
    try:
        query = {}
        if category:
            category = category.lower()
            if category not in SUPPORTED_CATEGORIES:
                raise ValueError("Unsupported waste category")
            query["predicted_category"] = category.lower()
        if search:
            query["original_filename"] = {"$regex": re.escape(search), "$options": "i"}
        collection = get_database()["analyses"]
        total = collection.count_documents(query)
        cursor = (
            collection.find(query)
            .sort("timestamp", -1)
            .skip((page - 1) * limit)
            .limit(limit)
        )
        return {
            "items": [_serialize(item) for item in cursor],
            "page": page,
            "limit": limit,
            "total": total,
        }
    except (PyMongoError, RuntimeError) as exc:
        raise RuntimeError("History could not be retrieved from MongoDB.") from exc


def get_analysis(analysis_id: str) -> dict | None:
    try:
        if not ObjectId.is_valid(analysis_id):
            return None
        item = get_database()["analyses"].find_one({"_id": ObjectId(analysis_id)})
        return _serialize(item) if item else None
    except (PyMongoError, RuntimeError) as exc:
        raise RuntimeError("Analysis could not be retrieved from MongoDB.") from exc


def delete_analysis(analysis_id: str) -> bool:
    try:
        if not ObjectId.is_valid(analysis_id):
            return False
        result = get_database()["analyses"].delete_one({"_id": ObjectId(analysis_id)})
        return result.deleted_count == 1
    except (PyMongoError, RuntimeError) as exc:
        raise RuntimeError("Analysis could not be deleted from MongoDB.") from exc
