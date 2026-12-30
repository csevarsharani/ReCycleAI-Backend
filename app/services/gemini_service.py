
import logging

from app.core.config import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    GEMINI_TIMEOUT_SECONDS,
)

logger = logging.getLogger(__name__)


def _fallback(category: str, question: str) -> dict:
    guidance = {
        "paper": (
            "Keep paper clean and dry. Remove plastic covers, tape and "
            "other contaminants. Reuse sheets where possible and send "
            "clean paper to an appropriate paper recycling facility."
        ),
        "plastic": (
            "Empty and rinse plastic containers. Separate different "
            "plastic types when required and check local recycling rules."
        ),
        "cardboard": (
            "Flatten cardboard boxes, keep them dry and remove tape "
            "and packaging materials before recycling."
        ),
        "glass": (
            "Empty and rinse glass containers. Separate broken glass "
            "and follow your local collection rules."
        ),
        "metal": (
            "Empty and rinse metal cans. Separate hazardous containers "
            "and follow local metal recycling guidelines."
        ),
        "organic": (
            "Separate food scraps and suitable garden waste. Compost "
            "them where possible using an appropriate composting method."
        ),
        "trash": (
            "Check whether the item can be reused or separated into "
            "recyclable materials. Dispose of remaining waste responsibly."
        ),
    }

    advice = guidance.get(
        category.lower(),
        "Separate the item safely and check local recycling guidelines."
    )

    return {
        "success": True,
        "fallback": True,
        "answer": advice,
    }


def explain(
    category: str,
    question: str,
    recycling: dict | None = None,
    prediction: dict | None = None,
) -> dict:

    if not GEMINI_API_KEY:
        logger.warning("Gemini API key is missing")
        return _fallback(category, question)

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(
            api_key=GEMINI_API_KEY,
            http_options=types.HttpOptions(
                timeout=int(GEMINI_TIMEOUT_SECONDS * 1000)
            ),
        )

        context = {
            "category": category,
            "prediction": prediction or {},
            "recycling_information": recycling or {},
            "question": question,
        }

        prompt = f"""
You are ReCycleAI, an expert waste management assistant.

Answer the user's question using the following context:
{context}

Instructions:
- Give practical and accurate recycling guidance.
- Explain how to prepare and dispose of this waste.
- Suggest ways to reuse or recycle it.
- Never invent classifier confidence.
- Mention that recycling rules vary by location.
- Use simple, friendly language.
- Keep the response clear and useful.
"""

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                thinking_config=types.ThinkingConfig(
                    thinking_level="LOW"
                ),
                max_output_tokens=500,
            ),
        )

        answer = (response.text or "").strip()

        if not answer:
            logger.warning("Gemini returned an empty response")
            return _fallback(category, question)

        return {
            "success": True,
            "fallback": False,
            "answer": answer,
        }

    except Exception:
        logger.exception("Gemini API request failed")
        return _fallback(category, question)
