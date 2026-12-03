from flask import Blueprint, jsonify, request, g
from app.middleware.auth_middleware import require_auth, optional_auth
from app.services.search_service import smart_search
from app.services.supabase_client import get_supabase_admin

search_bp = Blueprint("search", __name__, url_prefix="/api/search")


@search_bp.get("")
@optional_auth
def search():
    query = request.args.get("q", "").strip()
    tab = request.args.get("tab", "all").lower()
    if tab not in ("all", "posts", "people", "tribes", "hashtags"):
        tab = "all"
    emotion_tag = request.args.get("emotion_tag") or None
    limit = min(int(request.args.get("limit", 20)), 40)

    results = smart_search(
        query=query,
        tab=tab,
        emotion_tag=emotion_tag,
        user_id=g.user_id,
        limit=limit,
    )
    return jsonify(results), 200


@search_bp.get("/suggestions")
@optional_auth
def search_suggestions():
    """Return trending hashtags and curated semantic query prompts."""
    sb = get_supabase_admin()
    tags_res = sb.table("hashtags").select("tag, usage_count").order("usage_count", desc=True).limit(8).execute()
    trending_tags = [r["tag"] for r in (tags_res.data or [])]

    natural_prompts = [
        "Show me posts from students learning machine learning and building AI projects",
        "Find developers interested in web development and React",
        "Discover communities about artificial intelligence and Python",
        "Find discussions about interview preparation and career growth",
    ]
    return jsonify({
        "trending_hashtags": trending_tags,
        "suggested_queries": natural_prompts,
    }), 200


@search_bp.get("/history")
@require_auth
def get_search_history():
    sb = get_supabase_admin()
    res = (
        sb.table("search_history")
        .select("id, query, search_type, created_at")
        .eq("user_id", g.user_id)
        .order("created_at", desc=True)
        .limit(15)
        .execute()
    )
    return jsonify({"history": res.data or []}), 200


@search_bp.delete("/history")
@require_auth
def clear_search_history():
    sb = get_supabase_admin()
    sb.table("search_history").delete().eq("user_id", g.user_id).execute()
    return jsonify({"cleared": True}), 200
