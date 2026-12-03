import json
import re
from flask import Blueprint, jsonify, request, g
from app.middleware.auth_middleware import require_auth
from app.services.ai_gateway import run_llm_task
from app.services.moderation_service import moderate_content
from app.services.sentiment_service import analyze_sentiment
from app.services.analytics_service import get_creator_insights
from app.services.feed_service import get_personalized_feed
from app.services.recommendation_service import get_vibematch_suggestions
from app.services.companion_service import (
    get_companion_dashboard,
    generate_smart_replies,
    generate_icebreakers,
)
from app.utils.validators import validate_non_empty_text, require_uuid
from app.services.supabase_client import get_supabase_admin
from app.utils.error_handlers import AppError

ai_bp = Blueprint("ai", __name__, url_prefix="/api/ai")


@ai_bp.post("/generate-post")
@require_auth
def ai_generate_post():
    """AI FEATURE 1: AI Post Generator (ideas, captions, rewrite, grammar, tone, titles)."""
    data = request.get_json(silent=True) or {}
    idea = validate_non_empty_text(data.get("idea", ""), "idea", 1500)
    tone = str(data.get("tone", "Creative")).strip()[:40]
    mode = str(data.get("mode", "generate")).strip()[:40]
    provider = str(data.get("provider", "gemini")).lower()

    system_instruction = (
        "You are VibeNet's AI Post Generator. Help Vibers craft engaging, authentic Thoughts. "
        "Always respond with valid JSON containing keys: "
        "\"title\" (short catchy title), \"caption\" (well-written post body), "
        "\"hashtags\" (array of 3-5 lowercase tags without #), "
        "\"emotion_tag\" (one of: Joy, Curiosity, Nostalgia, Rage)."
    )
    prompt = (
        f"Mode: {mode}\n"
        f"Desired Tone: {tone}\n"
        f"User Idea / Draft: {idea}\n\n"
        "Generate an engaging VibeNet Thought. Return ONLY valid JSON."
    )

    ai_res = run_llm_task(
        prompt=prompt,
        system_instruction=system_instruction,
        preferred_provider=provider,
        feature="ai_post_generator",
        user_id=g.user_id,
        temperature=0.75,
        max_tokens=700,
    )

    raw = ai_res["text"]
    parsed = None
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if match:
        try:
            parsed = json.loads(match.group(0))
        except Exception:
            parsed = None

    if not parsed:
        parsed = {
            "title": "",
            "caption": raw,
            "hashtags": ["vibenet", "thoughts"],
            "emotion_tag": "Curiosity",
        }

    return jsonify({
        "generated": parsed,
        "provider": ai_res["provider"],
        "model": ai_res["model"],
    }), 200


@ai_bp.post("/suggest-hashtags")
@require_auth
def ai_suggest_hashtags():
    data = request.get_json(silent=True) or {}
    text = validate_non_empty_text(data.get("text", ""), "text", 2000)
    provider = str(data.get("provider", "groq")).lower()

    prompt = (
        f"Suggest 5 relevant, concise hashtags (lowercase, no spaces, no #) for this social post:\n{text}\n"
        "Respond ONLY with a JSON array of strings, e.g. [\"ai\", \"python\", \"coding\"]."
    )
    ai_res = run_llm_task(
        prompt=prompt,
        preferred_provider=provider,
        feature="suggest_hashtags",
        user_id=g.user_id,
        temperature=0.4,
        max_tokens=150,
    )

    tags = []
    match = re.search(r"\[.*\]", ai_res["text"], re.DOTALL)
    if match:
        try:
            tags = [str(t).strip().lstrip("#").lower() for t in json.loads(match.group(0))]
        except Exception:
            tags = []

    return jsonify({"hashtags": tags[:6], "provider": ai_res["provider"]}), 200


@ai_bp.post("/assistant")
@require_auth
def vibe_ai_assistant():
    """Dedicated conversational Vibe AI Assistant."""
    data = request.get_json(silent=True) or {}
    message = validate_non_empty_text(data.get("message", ""), "message", 2500)
    provider = str(data.get("provider", "gemini")).lower()
    history = data.get("history", [])

    history_ctx = ""
    if isinstance(history, list) and history:
        recent = history[-6:]
        history_ctx = "\n".join(
            f"{'Viber' if m.get('role') == 'user' else 'Vibe AI'}: {str(m.get('content', ''))[:400]}"
            for m in recent
        )

    system_instruction = (
        "You are Vibe AI, the friendly, intelligent assistant inside VibeNet Social Media Hub "
        "(Tagline: WHERE EVERY VIBE FINDS ITS TRIBE). "
        "VibeNet terminology: users are Vibers, posts are Thoughts, reactions are Echoes, comments are Reverberations, "
        "connections are Soul Links, communities are Tribes, trending topics are Trending Realms, and reputation is Aura. "
        "Help Vibers write Thoughts, brainstorm ideas, suggest hashtags, summarize discussions, discover Tribes, and learn VibeNet. "
        "Never fabricate private user data."
    )
    prompt = f"{history_ctx}\nViber: {message}\nVibe AI:" if history_ctx else message

    ai_res = run_llm_task(
        prompt=prompt,
        system_instruction=system_instruction,
        preferred_provider=provider,
        feature="vibe_ai_assistant",
        user_id=g.user_id,
        temperature=0.7,
        max_tokens=900,
    )

    return jsonify({
        "reply": ai_res["text"],
        "provider": ai_res["provider"],
        "model": ai_res["model"],
    }), 200


@ai_bp.post("/moderate")
@require_auth
def ai_moderate():
    data = request.get_json(silent=True) or {}
    text = validate_non_empty_text(data.get("text", ""), "text", 3000)
    result = moderate_content(text, target_type=data.get("target_type", "post"), user_id=g.user_id)
    return jsonify({"moderation": result}), 200


@ai_bp.post("/sentiment")
@require_auth
def ai_sentiment():
    data = request.get_json(silent=True) or {}
    text = validate_non_empty_text(data.get("text", ""), "text", 3000)
    result = analyze_sentiment(text)
    return jsonify({"sentiment": result}), 200


@ai_bp.get("/insights")
@require_auth
def ai_creator_insights():
    include_ai = request.args.get("include_ai", "true").lower() == "true"
    insights = get_creator_insights(g.user_id, include_ai_suggestions=include_ai)
    return jsonify(insights), 200


@ai_bp.get("/recommendations")
@require_auth
def ai_recommendations():
    limit = min(int(request.args.get("limit", 15)), 30)
    thoughts = get_personalized_feed(g.user_id, limit=limit, offset=0)
    return jsonify({"recommendations": thoughts}), 200


@ai_bp.get("/vibematch")
@require_auth
def ai_vibematch():
    limit = min(int(request.args.get("limit", 10)), 25)
    matches = get_vibematch_suggestions(g.user_id, limit=limit)
    return jsonify({"matches": matches}), 200


@ai_bp.post("/evolve-thought")
@require_auth
def ai_evolve_thought():
    """Thought Evolution: AI drafts a follow-up/derivative Thought for user approval before publishing."""
    data = request.get_json(silent=True) or {}
    post_id = require_uuid(data.get("post_id", ""), "post_id")
    angle = str(data.get("angle", "deep dive")).strip()[:100]
    provider = str(data.get("provider", "gemini")).lower()

    sb = get_supabase_admin()
    res = sb.table("posts").select("title, caption, emotion_tag").eq("id", post_id).limit(1).execute()
    if not res.data:
        raise AppError("Original Thought not found", 404, "NOT_FOUND")
    orig = res.data[0]

    prompt = (
        f"Original Thought:\nTitle: {orig.get('title', '')}\nCaption: {orig.get('caption', '')}\n\n"
        f"Generate a thoughtful follow-up / derivative Thought from this angle: '{angle}'. "
        "Return ONLY valid JSON: {\"title\": \"...\", \"caption\": \"...\", \"emotion_tag\": \"Curiosity|Joy|Nostalgia|Rage\"}."
    )
    ai_res = run_llm_task(
        prompt=prompt,
        preferred_provider=provider,
        feature="thought_evolution",
        user_id=g.user_id,
        temperature=0.75,
        max_tokens=500,
    )

    draft = {"title": "", "caption": ai_res["text"], "emotion_tag": orig.get("emotion_tag", "Curiosity")}
    match = re.search(r"\{.*\}", ai_res["text"], re.DOTALL)
    if match:
        try:
            draft = json.loads(match.group(0))
        except Exception:
            pass

    return jsonify({"draft": draft, "parent_post_id": post_id, "provider": ai_res["provider"]}), 200


@ai_bp.get("/companion/dashboard")
@require_auth
def companion_dashboard():
    """Vibe AI Personal Growth Companion dashboard (strictly scoped to g.user_id, requires consent)."""
    consent = request.args.get("consent", "false").lower() == "true"
    provider = str(request.args.get("provider", "gemini")).lower()
    data = get_companion_dashboard(g.user_id, consent=consent, provider=provider)
    return jsonify(data), 200


@ai_bp.post("/companion/smart-replies")
@require_auth
def companion_smart_replies():
    """Generate 3 contextual reply suggestions for comments or direct messages."""
    data = request.get_json(silent=True) or {}
    target_text = validate_non_empty_text(data.get("target_text", ""), "target_text", 2000)
    context_type = str(data.get("context_type", "comment")).strip()[:30]
    provider = str(data.get("provider", "groq")).lower()
    res = generate_smart_replies(g.user_id, target_text=target_text, context_type=context_type, provider=provider)
    return jsonify(res), 200


@ai_bp.post("/companion/icebreakers")
@require_auth
def companion_icebreakers():
    """Generate personalized conversation icebreakers based on shared interests."""
    data = request.get_json(silent=True) or {}
    target_user_id = require_uuid(data["target_user_id"], "target_user_id") if data.get("target_user_id") else None
    provider = str(data.get("provider", "gemini")).lower()
    res = generate_icebreakers(g.user_id, target_user_id=target_user_id, provider=provider)
    return jsonify(res), 200
