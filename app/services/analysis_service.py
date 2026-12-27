from app.database.repositories import analysis_repository
from app.services.prediction_service import predict
from app.services.recycling_service import get_guidance


def analyze_image(data: bytes, filename: str) -> dict:
    prediction = predict(data)
    recycling = get_guidance(prediction["category"])
    record = {
        "predicted_category": prediction["category"],
        "confidence": prediction["confidence"],
        "original_filename": filename,
        "recycling_instructions": recycling["instructions"],
        "disposal_recommendation": recycling["disposal"],
        "environmental_impact": recycling["environmental_impact"],
    }
    analysis_id = analysis_repository.save_analysis(record)
    return {
        "success": True,
        "prediction": prediction,
        "recycling": {
            "instructions": recycling["instructions"],
            "disposal": recycling["disposal"],
            "environmental_impact": recycling["environmental_impact"],
        },
        "analysis_id": analysis_id,
    }
