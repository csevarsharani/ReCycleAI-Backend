from typing import Any

from pydantic import BaseModel, Field, field_validator

from app.ml.labels import SUPPORTED_CATEGORIES

class AssistantRequest(BaseModel):
    category: str
    question: str = Field(min_length=1, max_length=500)
    context: dict[str, Any] | None = None

    @field_validator("category")
    @classmethod
    def supported_category(cls, value: str) -> str:
        normalized = value.lower()
        if normalized not in SUPPORTED_CATEGORIES:
            raise ValueError("Unsupported waste category")
        return normalized
