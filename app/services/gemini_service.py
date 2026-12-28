import logging

from app.core.config import GEMINI_API_KEY, GEMINI_MODEL, GEMINI_TIMEOUT_SECONDS

logger = logging.getLogger(__name__)



def _fallback(category: str, question: str) -> dict:
    return {
        "success": True,
        "fallback": True,
        "answer": (
            f"The classifier identified this item as {category}. "
            "Gemini is currently unavailable, so this fallback explanation cannot replace "
            "local recycling guidance. Check local recycling rules before disposal."
        ),
    }


def explain(
    category: str,
    question: str,
    recycling: dict | None = None,
    prediction: dict | None = None,
) -> dict:
    if not GEMINI_API_KEY:
        return _fallback(category, question)
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(
            api_key=GEMINI_API_KEY,
            http_options=types.HttpOptions(timeout=int(GEMINI_TIMEOUT_SECONDS * 1000)),
        )
        context = {
            "classifier_prediction": prediction or {"category": category},
            "recycling_information": recycling or {},
            "question": question,
        }
        prompt = (
            "Use the provided classifier prediction and recycling information as factual context. "
            "Do not override the category or invent confidence. Explain the answer clearly, "
            "cover why the item belongs to the category, how to recycle and prepare it, "
            "common mistakes, and environment-friendly alternatives. Mention local recycling "
            "rules can vary and avoid claims that an item is recyclable everywhere.\n"
            f"Context: {context}"
        )
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(temperature=0.2),
        )
        text = (response.text or "").strip()
        if not text:
            return _fallback(category, question)
        return {"success": True, "fallback": False, "answer": text}
   
    except Exception:
        logger.exception("Gemini API request failed")
        return _fallback(category, question)
