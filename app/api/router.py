from fastapi import APIRouter
from app.api.endpoints import health, analyze, history, assistant
router = APIRouter()
for module in (health, analyze, history, assistant):
    router.include_router(module.router)
