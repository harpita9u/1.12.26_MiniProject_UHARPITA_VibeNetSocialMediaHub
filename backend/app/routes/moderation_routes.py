from flask import Blueprint, jsonify, request, g
from app.middleware.auth_middleware import require_auth, require_moderator
from app.services.supabase_client import get_supabase_admin
from app.utils.validators import require_uuid, validate_non_empty_text
from app.utils.error_handlers import AppError

moderation_bp = Blueprint("moderation", __name__, url_prefix="/api/moderation")


@moderation_bp.post("/reports")
@require_auth
def submit_report():
    data = request.get_json(silent=True) or {}
    target_type = data.get("target_type", "post")
    if target_type not in ("post", "comment", "user"):
        raise AppError("target_type must be post, comment, or user", 400, "VALIDATION_ERROR")
    target_id = require_uuid(data.get("target_id", ""), "target_id")
    reason = validate_non_empty_text(data.get("reason", ""), "reason", 500)

    sb = get_supabase_admin()
    res = sb.table("reports").insert({
        "reporter_id": g.user_id,
        "target_type": target_type,
        "target_id": target_id,
        "reason": reason,
    }).execute()

    return jsonify({"report": res.data[0]}), 201


@moderation_bp.get("/queue")
@require_moderator
def get_moderation_queue():
    """Return flagged posts/comments and pending user reports for human review."""
    sb = get_supabase_admin()
    flagged_posts = (
        sb.table("posts")
        .select("id, author_id, title, caption, moderation_status, moderation_reason, created_at")
        .eq("moderation_status", "flagged")
        .order("created_at", desc=True)
        .limit(30)
        .execute()
    )
    flagged_comments = (
        sb.table("comments")
        .select("id, author_id, post_id, content, moderation_status, created_at")
        .eq("moderation_status", "flagged")
        .order("created_at", desc=True)
        .limit(30)
        .execute()
    )
    reports = (
        sb.table("reports")
        .select("*")
        .eq("status", "pending")
        .order("created_at", desc=True)
        .limit(30)
        .execute()
    )
    return jsonify({
        "flagged_posts": flagged_posts.data or [],
        "flagged_comments": flagged_comments.data or [],
        "pending_reports": reports.data or [],
    }), 200


@moderation_bp.post("/review/<target_type>/<target_id>")
@require_moderator
def review_flagged_item(target_type, target_id):
    if target_type not in ("post", "comment"):
        raise AppError("target_type must be post or comment", 400, "VALIDATION_ERROR")
    tid = require_uuid(target_id, "target_id")
    data = request.get_json(silent=True) or {}
    decision = data.get("decision")
    if decision not in ("approved", "blocked"):
        raise AppError("decision must be approved or blocked", 400, "VALIDATION_ERROR")
    reason = str(data.get("reason", "")).strip()[:300]

    sb = get_supabase_admin()
    table = "posts" if target_type == "post" else "comments"
    sb.table(table).update({"moderation_status": decision}).eq("id", tid).execute()

    sb.table("moderation_audit_logs").insert({
        "target_type": target_type,
        "target_id": tid,
        "action": f"human_{decision}",
        "reason": reason or f"Moderator marked as {decision}",
        "reviewed_by": g.user_id,
    }).execute()

    return jsonify({"reviewed": True, "target_id": tid, "decision": decision}), 200


@moderation_bp.get("/audit-logs")
@require_moderator
def get_audit_logs():
    sb = get_supabase_admin()
    res = sb.table("moderation_audit_logs").select("*").order("created_at", desc=True).limit(50).execute()
    return jsonify({"audit_logs": res.data or []}), 200
