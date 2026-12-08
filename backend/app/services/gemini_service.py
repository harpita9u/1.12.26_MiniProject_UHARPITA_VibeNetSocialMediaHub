import logging
from flask import current_app
from app.utils.error_handlers import AppError

logger = logging.getLogger(__name__)


def generate_with_gemini(prompt: str, system_instruction: str = "", temperature: float = 0.7, max_tokens: int = 1024) -> dict:
    """Invoke Google Gemini API using google-genai SDK."""
    api_key = current_app.config.get("GEMINI_API_KEY")
    model = current_app.config.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
    if not api_key or api_key.startswith("your-"):
        raise AppError("Gemini API key is not configured", 503, "GEMINI_NOT_CONFIGURED")

    try:
        import httpx
        from google import genai
        from google.genai import types

        client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(timeout=15000),
        )
        config = types.GenerateContentConfig(
            temperature=temperature,
            max_output_tokens=max_tokens,
            system_instruction=system_instruction or None,
        )
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=config,
        )
        text = (response.text or "").strip()
        if not text:
            raise AppError("Gemini returned an empty response", 502, "GEMINI_EMPTY_RESPONSE")
        return {"text": text, "provider": "gemini", "model": model}
    except AppError:
        raise
    except (TimeoutError, httpx.TimeoutException) as exc:
        logger.warning("Gemini API request timed out: %s", exc)
        raise AppError("Gemini provider timed out after 15s", 504, "GEMINI_TIMEOUT")
    except Exception as exc:
        logger.warning("Gemini API call failed: %s", exc)
        raise AppError(f"Gemini provider error: {exc}", 502, "GEMINI_ERROR")
