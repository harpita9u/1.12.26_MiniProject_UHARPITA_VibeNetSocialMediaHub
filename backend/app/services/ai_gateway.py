import time
import logging
from app.services.gemini_service import generate_with_gemini
from app.services.groq_service import generate_with_groq
from app.services.supabase_client import get_supabase_admin
from app.utils.error_handlers import AppError

logger = logging.getLogger(__name__)


def _log_ai_call(user_id: str | None, feature: str, provider: str, model: str, status: str, latency_ms: int):
    try:
        sb = get_supabase_admin()
        sb.table("ai_interaction_logs").insert({
            "user_id": user_id,
            "feature": feature,
            "provider": provider,
            "model": model,
            "status": status,
            "latency_ms": latency_ms,
        }).execute()
    except Exception:
        pass


def run_llm_task(
    prompt: str,
    system_instruction: str = "",
    preferred_provider: str = "gemini",
    feature: str = "general",
    user_id: str | None = None,
    temperature: float = 0.7,
    max_tokens: int = 1024,
) -> dict:
    """
    Execute an LLM task with automatic fallback:
    - If preferred_provider is 'gemini', tries Gemini first, then falls back to Groq.
    - If preferred_provider is 'groq', tries Groq first, then falls back to Gemini.
    - Raises AppError if both fail (never fabricates fake AI responses).
    """
    order = ["gemini", "groq"] if preferred_provider != "groq" else ["groq", "gemini"]
    errors = []

    for provider in order:
        start = time.perf_counter()
        try:
            if provider == "gemini":
                result = generate_with_gemini(prompt, system_instruction, temperature, max_tokens)
            else:
                result = generate_with_groq(prompt, system_instruction, temperature, max_tokens)
            latency_ms = int((time.perf_counter() - start) * 1000)
            _log_ai_call(user_id, feature, result["provider"], result["model"], "success", latency_ms)
            return result
        except AppError as exc:
            latency_ms = int((time.perf_counter() - start) * 1000)
            _log_ai_call(user_id, feature, provider, "", f"failed:{exc.code}", latency_ms)
            errors.append(f"{provider}: {exc.message}")

    raise AppError(
        "All configured AI providers failed or are unconfigured. " + " | ".join(errors),
        503,
        "AI_PROVIDERS_UNAVAILABLE",
    )
