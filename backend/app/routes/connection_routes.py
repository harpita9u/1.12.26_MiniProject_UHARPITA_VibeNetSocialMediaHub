from flask import Blueprint, jsonify, request, g
from app.middleware.auth_middleware import require_auth
from app.services.supabase_client import get_supabase_admin
from app.services.gamification_service import award_aura
from app.services.notification_service import create_notification
from app.utils.validators import require_uuid, validate_non_empty_text
from app.utils.error_handlers import AppError

connection_bp = Blueprint("connections", __name__, url_prefix="/api")


@connection_bp.post("/users/<user_id>/follow")
@require_auth
def toggle_follow(user_id):
    target_id = require_uuid(user_id, "user_id")
    if target_id == g.user_id:
        raise AppError("You cannot form a Soul Link with yourself", 400, "SELF_FOLLOW")

    sb = get_supabase_admin()
    existing = (
        sb.table("follows")
        .select("id")
        .eq("follower_id", g.user_id)
        .eq("following_id", target_id)
        .limit(1)
        .execute()
    )

    if existing.data:
        sb.table("follows").delete().eq("id", existing.data[0]["id"]).execute()
        return jsonify({"following": False, "target_id": target_id}), 200

    sb.table("follows").insert({
        "follower_id": g.user_id,
        "following_id": target_id,
    }).execute()
    award_aura(g.user_id, "soul_link", reference_id=f"{g.user_id}:{target_id}")
    create_notification(
        target_id,
        g.user_id,
        "soul_link",
        "Formed a new Soul Link with you",
        reference_id=g.user_id,
    )
    return jsonify({"following": True, "target_id": target_id}), 201


@connection_bp.get("/users/<user_id>/connections")
@require_auth
def get_connections(user_id):
    uid = require_uuid(user_id, "user_id")
    sb = get_supabase_admin()

    followers_res = (
        sb.table("follows")
        .select("follower_id, profiles!follows_follower_id_fkey(id, username, display_name, avatar_url, aura_level, aura_color)")
        .eq("following_id", uid)
        .execute()
    )
    following_res = (
        sb.table("follows")
        .select("following_id, profiles!follows_following_id_fkey(id, username, display_name, avatar_url, aura_level, aura_color)")
        .eq("follower_id", uid)
        .execute()
    )

    followers = [r["profiles"] for r in (followers_res.data or []) if r.get("profiles")]
    following = [r["profiles"] for r in (following_res.data or []) if r.get("profiles")]
    follower_ids = {f["id"] for f in followers}
    mutual = [f for f in following if f["id"] in follower_ids]

    return jsonify({
        "followers": followers,
        "following": following,
        "mutual": mutual,
    }), 200


@connection_bp.get("/messages")
@require_auth
def list_conversations():
    """Return recent Soul Link conversation threads for the authenticated Viber."""
    sb = get_supabase_admin()
    res = (
        sb.table("direct_messages")
        .select("*")
        .or_(f"sender_id.eq.{g.user_id},receiver_id.eq.{g.user_id}")
        .order("created_at", desc=True)
        .limit(100)
        .execute()
    )
    peers = {}
    for msg in (res.data or []):
        peer_id = msg["receiver_id"] if msg["sender_id"] == g.user_id else msg["sender_id"]
        if peer_id not in peers:
            peers[peer_id] = msg

    peer_ids = list(peers.keys())
    profiles_map = {}
    if peer_ids:
        p_res = sb.table("profiles").select(
            "id, username, display_name, avatar_url, aura_level, aura_color"
        ).in_("id", peer_ids).execute()
        profiles_map = {p["id"]: p for p in (p_res.data or [])}

    threads = [
        {"peer": profiles_map.get(pid, {"id": pid}), "last_message": msg}
        for pid, msg in peers.items()
    ]
    return jsonify({"threads": threads}), 200


@connection_bp.get("/messages/<peer_id>")
@require_auth
def get_thread_messages(peer_id):
    pid = require_uuid(peer_id, "peer_id")
    sb = get_supabase_admin()
    res = (
        sb.table("direct_messages")
        .select("*")
        .or_(
            f"and(sender_id.eq.{g.user_id},receiver_id.eq.{pid}),"
            f"and(sender_id.eq.{pid},receiver_id.eq.{g.user_id})"
        )
        .order("created_at", desc=False)
        .limit(100)
        .execute()
    )
    # Mark incoming messages as read
    sb.table("direct_messages").update({"is_read": True}).eq("sender_id", pid).eq("receiver_id", g.user_id).eq("is_read", False).execute()
    return jsonify({"messages": res.data or []}), 200


@connection_bp.post("/messages/<peer_id>")
@require_auth
def send_direct_message(peer_id):
    pid = require_uuid(peer_id, "peer_id")
    if pid == g.user_id:
        raise AppError("Cannot send direct messages to yourself", 400, "INVALID_RECIPIENT")
    data = request.get_json(silent=True) or {}
    content = validate_non_empty_text(data.get("content", ""), "content", 2000)

    sb = get_supabase_admin()
    res = sb.table("direct_messages").insert({
        "sender_id": g.user_id,
        "receiver_id": pid,
        "content": content,
    }).execute()
    create_notification(pid, g.user_id, "message", f"Sent you a message: \"{content[:50]}\"", reference_id=g.user_id)
    return jsonify({"message": res.data[0]}), 201
