from fastapi import APIRouter, HTTPException, Query

from app.database.repositories import analysis_repository

router = APIRouter()


@router.get("/history")
def get_all(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    category: str | None = Query(None),
    search: str | None = Query(None, max_length=100),
):
    try:
        return {"success": True, **analysis_repository.get_history(page, limit, category, search)}
    except ValueError:
        raise HTTPException(422, "Unsupported category filter.")
    except RuntimeError:
        raise HTTPException(503, "History storage is unavailable.")


@router.get("/history/{id}")
def get_one(id: str):
    try:
        item = analysis_repository.get_analysis(id)
    except RuntimeError:
        raise HTTPException(503, "History storage is unavailable.")
    if item is None:
        raise HTTPException(404, "Analysis record not found.")
    return {"success": True, "item": item}


@router.delete("/history/{id}")
def delete_one(id: str):
    try:
        deleted = analysis_repository.delete_analysis(id)
    except RuntimeError:
        raise HTTPException(503, "History storage is unavailable.")
    if not deleted:
        raise HTTPException(404, "Analysis record not found.")
    return {"success": True, "deleted": True}
