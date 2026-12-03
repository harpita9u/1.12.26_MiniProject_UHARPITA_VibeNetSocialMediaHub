from flask import Blueprint, jsonify, request, g
from app.middleware.auth_middleware import require_auth, optional_auth
from app.services.supabase_client import get_supabase_admin
from app.services.gamification_service import compute_aura_tier
from app.services.post_service import enrich_posts
from app.utils.validators import require_uuid, validate_non_empty_text
from app.utils.error_handlers import AppError

profile_bp = Blueprint("profiles", __name__, url_prefix="/api/profiles")


@profile_bp.get("")
@optional_auth
def list_profiles():
    sb = get_supabase_admin()
    limit = min(int(request.args.get("limit", 20)), 50)
    res = (
        sb.table("profiles")
        .select("id, username, display_name, bio, location, avatar_url, aura_points, aura_level, aura_color, created_at")
        .eq("is_suspended", False)
        .order("aura_points", desc=True)
        .limit(limit)
        .execute()
    )
    return jsonify({"profiles": res.data or []}), 200


@profile_bp.get("/leaderboard")
def aura_leaderboard():
    sb = get_supabase_admin()
    limit = min(int(request.args.get("limit", 10)), 25)
    res = (
        sb.table("profiles")
        .select("id, username, display_name, avatar_url, aura_points, aura_level, aura_color")
        .eq("is_suspended", False)
        .order("aura_points", desc=True)
        .limit(limit)
        .execute()
    )
    leaders = []
    for idx, row in enumerate(res.data or [], start=1):
        _, _, tier_name = compute_aura_tier(row.get("aura_points", 0))
        leaders.append({**row, "rank": idx, "aura_tier_name": tier_name})
    return jsonify({"leaderboard": leaders}), 200


@profile_bp.get("/<user_id>")
@optional_auth
def get_profile(user_id):
    uid = require_uuid(user_id, "user_id")
    sb = get_supabase_admin()

    prof_res = sb.table("profiles").select(
        "id, username, display_name, bio, location, avatar_url, aura_points, aura_level, aura_color, created_at"
    ).eq("id", uid).limit(1).execute()
    if not prof_res.data:
        raise AppError("Viber not found", 404, "NOT_FOUND")

    profile = prof_res.data[0]
    _, _, tier_name = compute_aura_tier(profile.get("aura_points", 0))
    profile["aura_tier_name"] = tier_name

    interests_res = sb.table("user_interests").select("interest").eq("user_id", uid).execute()
    profile["interests"] = [r["interest"] for r in (interests_res.data or [])]

    badges_res = sb.table("user_badges").select("earned_at, badges(*)").eq("user_id", uid).execute()
    profile["badges"] = [
        {**r["badges"], "earned_at": r["earned_at"]}
        for r in (badges_res.data or [])
        if r.get("badges")
    ]

    followers_res = sb.table("follows").select("id", count="exact").eq("following_id", uid).execute()
    following_res = sb.table("follows").select("id", count="exact").eq("follower_id", uid).execute()
    profile["followers_count"] = followers_res.count or 0
    profile["following_count"] = following_res.count or 0

    is_following = False
    if g.user_id and g.user_id != uid:
        f_check = (
            sb.table("follows")
            .select("id")
            .eq("follower_id", g.user_id)
            .eq("following_id", uid)
            .limit(1)
            .execute()
        )
        is_following = bool(f_check.data)
    profile["is_following"] = is_following

    # Fetch recent Thoughts by this Viber
    posts_res = (
        sb.table("posts")
        .select("*")
        .eq("author_id", uid)
        .eq("moderation_status", "approved")
        .order("created_at", desc=True)
        .limit(20)
        .execute()
    )
    thoughts = enrich_posts(posts_res.data or [], g.user_id)

    return jsonify({"profile": profile, "thoughts": thoughts}), 200


@profile_bp.put("/me")
@require_auth
def update_my_profile():
    """Update authenticated Viber's own profile (never allows modifying aura_points or role)."""
    data = request.get_json(silent=True) or {}
    sb = get_supabase_admin()
    uid = g.user_id

    update_fields = {}
    if "display_name" in data:
        update_fields["display_name"] = validate_non_empty_text(data["display_name"], "display_name", 60)
    if "username" in data:
        username = validate_non_empty_text(data["username"], "username", 30).lower().replace(" ", "_")
        existing = sb.table("profiles").select("id").eq("username", username).neq("id", uid).limit(1).execute()
        if existing.data:
            raise AppError("Username is already taken", 409, "USERNAME_TAKEN")
        update_fields["username"] = username
    if "bio" in data:
        update_fields["bio"] = str(data["bio"])[:300]
    if "location" in data:
        update_fields["location"] = str(data["location"])[:80]
    if "avatar_url" in data:
        update_fields["avatar_url"] = str(data["avatar_url"])[:500]

    if update_fields:
        sb.table("profiles").update(update_fields).eq("id", uid).execute()

    if "interests" in data and isinstance(data["interests"], list):
        cleaned_interests = sorted({
            str(i).strip().lower() for i in data["interests"] if str(i).strip()
        })[:15]
        sb.table("user_interests").delete().eq("user_id", uid).execute()
        if cleaned_interests:
            sb.table("user_interests").insert([
                {"user_id": uid, "interest": intr} for intr in cleaned_interests
            ]).execute()

    prof_res = sb.table("profiles").select("*").eq("id", uid).limit(1).execute()
    profile = prof_res.data[0]
    int_res = sb.table("user_interests").select("interest").eq("user_id", uid).execute()
    profile["interests"] = [r["interest"] for r in (int_res.data or [])]

    return jsonify({"profile": profile}), 200
