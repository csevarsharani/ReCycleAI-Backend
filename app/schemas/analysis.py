from pydantic import BaseModel, Field

class Prediction(BaseModel):
    category: str
    confidence: float = Field(ge=0, le=1)

class Recycling(BaseModel):
    instructions: list[str]
    disposal: str
    environmental_impact: str

class AnalysisResponse(BaseModel):
    success: bool
    prediction: Prediction
    recycling: Recycling
    analysis_id: str | None = None
