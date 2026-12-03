from flask import Blueprint, jsonify, g
from app.middleware.auth_middleware import require_auth
from app.services.supabase_client import get_supabase_admin
from app.utils.validators import require_uuid

notification_bp = Blueprint("notifications", __name__, url_prefix="/api/notifications")


@notification_bp.get("")
@require_auth
def list_notifications():
    sb = get_supabase_admin()
    res = (
        sb.table("notifications")
        .select("*, actor:profiles!notifications_actor_id_fkey(id, username, display_name, avatar_url, aura_color)")
        .eq("user_id", g.user_id)
        .order("created_at", desc=True)
        .limit(40)
        .execute()
    )
    items = res.data or []
    unread_count = sum(1 for n in items if not n.get("is_read"))
    return jsonify({"notifications": items, "unread_count": unread_count}), 200


@notification_bp.post("/<notif_id>/read")
@require_auth
def mark_read(notif_id):
    nid = require_uuid(notif_id, "notif_id")
    sb = get_supabase_admin()
    sb.table("notifications").update({"is_read": True}).eq("id", nid).eq("user_id", g.user_id).execute()
    return jsonify({"read": True}), 200


@notification_bp.post("/read-all")
@require_auth
def mark_all_read():
    sb = get_supabase_admin()
    sb.table("notifications").update({"is_read": True}).eq("user_id", g.user_id).eq("is_read", False).execute()
    return jsonify({"read_all": True}), 200
