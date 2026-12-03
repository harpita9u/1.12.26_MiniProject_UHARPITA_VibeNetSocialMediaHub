import json
import logging
import re
from app.services.ai_gateway import run_llm_task
from app.services.supabase_client import get_supabase_admin
from app.utils.error_handlers import AppError

logger = logging.getLogger(__name__)

# High-severity disallowed patterns (blocked immediately)
BLOCKED_PATTERNS = [
    r"\b(kill\s+yourself|kys|suicide\s+instructions)\b",
    r"\b(csam|child\s+porn)\b",
    r"\b(doxx|swat\s+him|swat\s+her)\b",
]

# Ambiguous / suspicious patterns (flagged for human moderator review or LLM check)
SUSPICIOUS_PATTERNS = [
    r"\b(idiot|moron|stupid|loser|trash|hate\s+you|shut\s+up|pathetic)\b",
    r"\b(buy\s+followers|free\s+crypto|click\s+this\s+link|dm\s+for\s+money)\b",
    r"(https?://\S+.*){3,}",  # excessive links / spam
]


def moderate_content(text: str, target_type: str = "post", target_id: str | None = None, user_id: str | None = None) -> dict:
    """
    Analyze user-generated text for abuse, harassment, spam, or harmful content.
    Returns:
        status: 'approved' | 'flagged' | 'blocked'
        reason: explanation string
        confidence: float (0.0 - 1.0)
        method: 'policy_rules' | 'ai_llm'
    """
    cleaned = (text or "").strip()
    if not cleaned:
        return {"status": "approved", "reason": "", "confidence": 1.0, "method": "policy_rules"}

    lowered = cleaned.lower()

    # 1. Hard-block clearly disallowed content
    for pattern in BLOCKED_PATTERNS:
        if re.search(pattern, lowered):
            result = {
                "status": "blocked",
                "reason": "Content violates VibeNet safety policy (severe harm or abuse).",
                "confidence": 0.95,
                "method": "policy_rules",
            }
            _log_moderation(target_type, target_id, result)
            return result

    # 2. Check suspicious patterns -> consult LLM if configured, else flag for human review
    suspicious_hit = any(re.search(p, lowered) for p in SUSPICIOUS_PATTERNS)

    if suspicious_hit:
        try:
            llm_prompt = (
                "You are a content safety moderator for VibeNet social media. "
                "Classify the following text into one of: approved, flagged, blocked. "
                "Use 'flagged' for borderline/uncertain cases so a human moderator can review. "
                "Respond ONLY with valid JSON: {\"status\": \"approved|flagged|blocked\", \"reason\": \"short reason\", \"confidence\": 0.0-1.0}.\n\n"
                f"Text: {cleaned[:1500]}"
            )
            ai_res = run_llm_task(
                prompt=llm_prompt,
                preferred_provider="groq",
                feature="content_moderation",
                user_id=user_id,
                temperature=0.1,
                max_tokens=200,
            )
            raw = ai_res["text"].strip()
            json_match = re.search(r"\{.*\}", raw, re.DOTALL)
            if json_match:
                parsed = json.loads(json_match.group(0))
                status = parsed.get("status", "flagged")
                if status not in ("approved", "flagged", "blocked"):
                    status = "flagged"
                result = {
                    "status": status,
                    "reason": parsed.get("reason", "Flagged by AI moderation for review."),
                    "confidence": float(parsed.get("confidence", 0.75)),
                    "method": f"ai_{ai_res['provider']}",
                }
                if status != "approved":
                    _log_moderation(target_type, target_id, result)
                return result
        except AppError:
            # If LLM providers are unavailable, conservatively flag suspicious content for human review
            pass
        except Exception as exc:
            logger.warning("Moderation JSON parse fallback: %s", exc)

        result = {
            "status": "flagged",
            "reason": "Potentially toxic or spam-like content flagged for moderator review.",
            "confidence": 0.7,
            "method": "policy_rules",
        }
        _log_moderation(target_type, target_id, result)
        return result

    return {"status": "approved", "reason": "", "confidence": 0.9, "method": "policy_rules"}


def _log_moderation(target_type: str, target_id: str | None, result: dict):
    if not target_id:
        return
    try:
        sb = get_supabase_admin()
        sb.table("moderation_audit_logs").insert({
            "target_type": target_type,
            "target_id": target_id,
            "action": result["status"],
            "reason": result["reason"],
            "ai_confidence": result["confidence"],
        }).execute()
    except Exception as exc:
        logger.warning("Failed to write moderation audit log: %s", exc)
