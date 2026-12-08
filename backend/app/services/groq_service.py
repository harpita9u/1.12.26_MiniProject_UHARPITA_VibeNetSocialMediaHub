import logging
from flask import current_app
from app.utils.error_handlers import AppError

logger = logging.getLogger(__name__)


def generate_with_groq(prompt: str, system_instruction: str = "", temperature: float = 0.7, max_tokens: int = 1024) -> dict:
    """Invoke Groq API using official groq SDK."""
    api_key = current_app.config.get("GROQ_API_KEY")
    model = current_app.config.get("GROQ_MODEL", "openai/gpt-oss-120b")
    if not api_key or api_key.startswith("your-"):
        raise AppError("Groq API key is not configured", 503, "GROQ_NOT_CONFIGURED")

    try:
        import httpx
        from groq import APITimeoutError, Groq

        client = Groq(api_key=api_key, timeout=15.0)
        messages = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        messages.append({"role": "user", "content": prompt})

        chat_completion = client.chat.completions.create(
            messages=messages,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        text = (chat_completion.choices[0].message.content or "").strip()
        if not text:
            raise AppError("Groq returned an empty response", 502, "GROQ_EMPTY_RESPONSE")
        return {"text": text, "provider": "groq", "model": model}
    except AppError:
        raise
    except (APITimeoutError, TimeoutError, httpx.TimeoutException) as exc:
        logger.warning("Groq API request timed out: %s", exc)
        raise AppError("Groq provider timed out after 15s", 504, "GROQ_TIMEOUT")
    except Exception as exc:
        logger.warning("Groq API call failed: %s", exc)
        raise AppError(f"Groq provider error: {exc}", 502, "GROQ_ERROR")
