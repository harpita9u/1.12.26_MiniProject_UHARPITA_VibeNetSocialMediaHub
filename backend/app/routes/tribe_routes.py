import re
from flask import Blueprint, jsonify, request, g
from app.middleware.auth_middleware import require_auth, optional_auth
from app.services.supabase_client import get_supabase_admin
from app.services.post_service import enrich_posts
from app.services.gamification_service import award_aura
from app.utils.validators import require_uuid, validate_non_empty_text
from app.utils.error_handlers import AppError

tribe_bp = Blueprint("tribes", __name__, url_prefix="/api/tribes")


@tribe_bp.get("")
@optional_auth
def list_tribes():
    sb = get_supabase_admin()
    category = request.args.get("category")
    query = sb.table("tribes").select("*").eq("is_private", False)
    if category and category != "All":
        query = query.eq("category", category)
    res = query.order("member_count", desc=True).limit(50).execute()
    tribes = res.data or []

    joined_ids = set()
    if g.user_id:
        m_res = sb.table("tribe_members").select("tribe_id").eq("user_id", g.user_id).execute()
        joined_ids = {r["tribe_id"] for r in (m_res.data or [])}

    for t in tribes:
        t["is_member"] = t["id"] in joined_ids

    return jsonify({"tribes": tribes}), 200


@tribe_bp.post("")
@require_auth
def create_tribe():
    data = request.get_json(silent=True) or {}
    name = validate_non_empty_text(data.get("name", ""), "name", 60)
    description = validate_non_empty_text(data.get("description", ""), "description", 400)
    category = str(data.get("category", "General")).strip()[:40] or "General"
    is_private = bool(data.get("is_private", False))

    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    sb = get_supabase_admin()

    existing = sb.table("tribes").select("id").eq("slug", slug).limit(1).execute()
    if existing.data:
        raise AppError("A Tribe with a similar name already exists", 409, "TRIBE_EXISTS")

    res = sb.table("tribes").insert({
        "name": name,
        "slug": slug,
        "description": description,
        "category": category,
        "is_private": is_private,
        "created_by": g.user_id,
        "member_count": 1,
    }).execute()
    tribe = res.data[0]

    sb.table("tribe_members").insert({
        "tribe_id": tribe["id"],
        "user_id": g.user_id,
        "role": "owner",
    }).execute()

    award_aura(g.user_id, "create_tribe", reference_id=tribe["id"])
    tribe["is_member"] = True
    return jsonify({"tribe": tribe}), 201


@tribe_bp.get("/<tribe_id>")
@optional_auth
def get_tribe(tribe_id):
    tid = require_uuid(tribe_id, "tribe_id")
    sb = get_supabase_admin()

    res = sb.table("tribes").select("*").eq("id", tid).limit(1).execute()
    if not res.data:
        raise AppError("Tribe not found", 404, "NOT_FOUND")
    tribe = res.data[0]

    is_member = False
    if g.user_id:
        m_check = sb.table("tribe_members").select("id").eq("tribe_id", tid).eq("user_id", g.user_id).limit(1).execute()
        is_member = bool(m_check.data)

    if tribe.get("is_private") and not is_member:
        raise AppError("This Tribe is private", 403, "FORBIDDEN")

    tribe["is_member"] = is_member

    members_res = (
        sb.table("tribe_members")
        .select("role, joined_at, profiles(id, username, display_name, avatar_url, aura_level, aura_color)")
        .eq("tribe_id", tid)
        .limit(50)
        .execute()
    )
    members = [
        {**r["profiles"], "tribe_role": r["role"], "joined_at": r["joined_at"]}
        for r in (members_res.data or [])
        if r.get("profiles")
    ]

    posts_res = (
        sb.table("posts")
        .select("*")
        .eq("tribe_id", tid)
        .eq("moderation_status", "approved")
        .order("created_at", desc=True)
        .limit(30)
        .execute()
    )
    thoughts = enrich_posts(posts_res.data or [], g.user_id)

    return jsonify({"tribe": tribe, "members": members, "thoughts": thoughts}), 200


@tribe_bp.post("/<tribe_id>/join")
@require_auth
def toggle_join_tribe(tribe_id):
    tid = require_uuid(tribe_id, "tribe_id")
    sb = get_supabase_admin()

    t_res = sb.table("tribes").select("id, member_count").eq("id", tid).limit(1).execute()
    if not t_res.data:
        raise AppError("Tribe not found", 404, "NOT_FOUND")

    existing = (
        sb.table("tribe_members")
        .select("id")
        .eq("tribe_id", tid)
        .eq("user_id", g.user_id)
        .limit(1)
        .execute()
    )

    current_count = t_res.data[0].get("member_count", 0)
    if existing.data:
        sb.table("tribe_members").delete().eq("id", existing.data[0]["id"]).execute()
        new_count = max(current_count - 1, 0)
        sb.table("tribes").update({"member_count": new_count}).eq("id", tid).execute()
        return jsonify({"joined": False, "member_count": new_count}), 200

    sb.table("tribe_members").insert({
        "tribe_id": tid,
        "user_id": g.user_id,
        "role": "member",
    }).execute()
    new_count = current_count + 1
    sb.table("tribes").update({"member_count": new_count}).eq("id", tid).execute()
    award_aura(g.user_id, "join_tribe", reference_id=tid)
    return jsonify({"joined": True, "member_count": new_count}), 201
