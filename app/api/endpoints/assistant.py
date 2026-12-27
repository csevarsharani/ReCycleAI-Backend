from fastapi import APIRouter

from app.schemas.assistant import AssistantRequest
from app.services.gemini_service import explain

router = APIRouter()


@router.post("/assistant")
def assistant(body: AssistantRequest):
    context = body.context or {}
    prediction = context.get("prediction", {"category": body.category})
    recycling = context.get("recycling", {})
    return explain(body.category, body.question, recycling, prediction)
