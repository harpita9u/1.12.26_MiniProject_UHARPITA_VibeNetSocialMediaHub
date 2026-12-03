from flask import Blueprint, jsonify, request, g
from app.middleware.auth_middleware import require_auth
from app.services.supabase_client import get_supabase_admin
from app.services.gamification_service import award_aura
from app.services.notification_service import create_notification
from app.utils.validators import require_uuid, validate_reaction_type
from app.utils.error_handlers import AppError

reaction_bp = Blueprint("reactions", __name__, url_prefix="/api/posts")


@reaction_bp.post("/<post_id>/reactions")
@require_auth
def toggle_reaction(post_id):
    """Toggle an Echo (reaction) on a Thought. Prevents duplicate reactions of the same type."""
    pid = require_uuid(post_id, "post_id")
    data = request.get_json(silent=True) or {}
    reaction_type = validate_reaction_type(data.get("reaction_type", "like"))

    sb = get_supabase_admin()
    post_res = sb.table("posts").select("author_id").eq("id", pid).limit(1).execute()
    if not post_res.data:
        raise AppError("Thought not found", 404, "NOT_FOUND")
    post_author_id = post_res.data[0]["author_id"]

    existing = (
        sb.table("reactions")
        .select("id")
        .eq("post_id", pid)
        .eq("user_id", g.user_id)
        .eq("reaction_type", reaction_type)
        .limit(1)
        .execute()
    )

    if existing.data:
        sb.table("reactions").delete().eq("id", existing.data[0]["id"]).execute()
        action = "removed"
    else:
        sb.table("reactions").insert({
            "post_id": pid,
            "user_id": g.user_id,
            "reaction_type": reaction_type,
        }).execute()
        action = "added"
        award_aura(post_author_id, "receive_echo", reference_id=f"{pid}:{g.user_id}:{reaction_type}")
        create_notification(
            post_author_id,
            g.user_id,
            "echo",
            f"Sent a {reaction_type} Echo to your Thought",
            reference_id=pid,
        )

    # Return updated counts for this post
    all_res = sb.table("reactions").select("reaction_type, user_id").eq("post_id", pid).execute()
    counts = {}
    user_echoes = []
    for row in (all_res.data or []):
        rt = row["reaction_type"]
        counts[rt] = counts.get(rt, 0) + 1
        if row["user_id"] == g.user_id:
            user_echoes.append(rt)

    return jsonify({
        "action": action,
        "reaction_type": reaction_type,
        "echo_counts": counts,
        "total_echoes": sum(counts.values()),
        "user_echoes": user_echoes,
    }), 200
