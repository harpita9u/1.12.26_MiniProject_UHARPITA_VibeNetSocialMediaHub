from flask import Blueprint, jsonify, request, g
from app.middleware.auth_middleware import require_auth, optional_auth
from app.services.supabase_client import get_supabase_admin
from app.services.moderation_service import moderate_content
from app.services.sentiment_service import analyze_sentiment
from app.services.gamification_service import award_aura
from app.services.notification_service import create_notification
from app.utils.validators import require_uuid, validate_non_empty_text
from app.utils.error_handlers import AppError

comment_bp = Blueprint("comments", __name__, url_prefix="/api")


@comment_bp.get("/posts/<post_id>/comments")
@optional_auth
def list_comments(post_id):
    pid = require_uuid(post_id, "post_id")
    sb = get_supabase_admin()
    res = (
        sb.table("comments")
        .select("*, author:profiles!comments_author_id_fkey(id, username, display_name, avatar_url, aura_level, aura_color)")
        .eq("post_id", pid)
        .eq("moderation_status", "approved")
        .order("created_at", desc=False)
        .execute()
    )
    return jsonify({"reverberations": res.data or []}), 200


@comment_bp.post("/posts/<post_id>/comments")
@require_auth
def create_comment(post_id):
    pid = require_uuid(post_id, "post_id")
    data = request.get_json(silent=True) or {}
    content = validate_non_empty_text(data.get("content", ""), "content", 1500)
    parent_comment_id = require_uuid(data["parent_comment_id"], "parent_comment_id") if data.get("parent_comment_id") else None

    mod_res = moderate_content(content, target_type="comment", user_id=g.user_id)
    if mod_res["status"] == "blocked":
        raise AppError(mod_res["reason"], 422, "CONTENT_BLOCKED", details=mod_res)

    sentiment = analyze_sentiment(content)
    sb = get_supabase_admin()

    post_res = sb.table("posts").select("author_id").eq("id", pid).limit(1).execute()
    if not post_res.data:
        raise AppError("Thought not found", 404, "NOT_FOUND")
    post_author_id = post_res.data[0]["author_id"]

    res = sb.table("comments").insert({
        "post_id": pid,
        "author_id": g.user_id,
        "parent_comment_id": parent_comment_id,
        "content": content,
        "sentiment_label": sentiment["label"],
        "sentiment_score": sentiment["score"],
        "moderation_status": mod_res["status"],
    }).execute()

    created = res.data[0]
    if mod_res["status"] == "approved":
        award_aura(post_author_id, "receive_reverberation", reference_id=created["id"])
        create_notification(
            post_author_id,
            g.user_id,
            "reverberation",
            f"Left a Reverberation on your Thought: \"{content[:60]}\"",
            reference_id=pid,
        )

    full_res = (
        sb.table("comments")
        .select("*, author:profiles!comments_author_id_fkey(id, username, display_name, avatar_url, aura_level, aura_color)")
        .eq("id", created["id"])
        .limit(1)
        .execute()
    )
    return jsonify({"reverberation": full_res.data[0], "moderation": mod_res}), 201


@comment_bp.put("/comments/<comment_id>")
@require_auth
def update_comment(comment_id):
    cid = require_uuid(comment_id, "comment_id")
    data = request.get_json(silent=True) or {}
    content = validate_non_empty_text(data.get("content", ""), "content", 1500)

    sb = get_supabase_admin()
    existing = sb.table("comments").select("author_id").eq("id", cid).limit(1).execute()
    if not existing.data:
        raise AppError("Reverberation not found", 404, "NOT_FOUND")
    if existing.data[0]["author_id"] != g.user_id:
        raise AppError("You can only edit your own Reverberations", 403, "FORBIDDEN")

    mod_res = moderate_content(content, target_type="comment", target_id=cid, user_id=g.user_id)
    if mod_res["status"] == "blocked":
        raise AppError(mod_res["reason"], 422, "CONTENT_BLOCKED")

    sentiment = analyze_sentiment(content)
    res = sb.table("comments").update({
        "content": content,
        "sentiment_label": sentiment["label"],
        "sentiment_score": sentiment["score"],
        "moderation_status": mod_res["status"],
    }).eq("id", cid).execute()

    return jsonify({"reverberation": res.data[0]}), 200


@comment_bp.delete("/comments/<comment_id>")
@require_auth
def delete_comment(comment_id):
    cid = require_uuid(comment_id, "comment_id")
    sb = get_supabase_admin()
    existing = sb.table("comments").select("author_id").eq("id", cid).limit(1).execute()
    if not existing.data:
        raise AppError("Reverberation not found", 404, "NOT_FOUND")
    if existing.data[0]["author_id"] != g.user_id:
        raise AppError("You can only delete your own Reverberations", 403, "FORBIDDEN")

    sb.table("comments").delete().eq("id", cid).execute()
    return jsonify({"deleted": True, "comment_id": cid}), 200
