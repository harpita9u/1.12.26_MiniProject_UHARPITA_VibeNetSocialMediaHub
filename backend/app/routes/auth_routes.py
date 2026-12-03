from flask import Blueprint, jsonify, g
from app.middleware.auth_middleware import require_auth
from app.services.supabase_client import get_supabase_admin
from app.services.gamification_service import compute_aura_tier

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.get("/me")
@require_auth
def get_me():
    """Return the authenticated Viber's profile, interests, and badges."""
    sb = get_supabase_admin()
    user_id = g.user_id

    prof_res = sb.table("profiles").select("*").eq("id", user_id).limit(1).execute()
    if not prof_res.data:
        # Auto-provision profile if trigger didn't run
        email = (g.user_claims or {}).get("email", "viber@vibenet.app")
        base_username = email.split("@")[0].lower()
        sb.table("profiles").insert({
            "id": user_id,
            "username": f"{base_username}_{user_id[:4]}",
            "display_name": base_username,
        }).execute()
        prof_res = sb.table("profiles").select("*").eq("id", user_id).limit(1).execute()

    profile = prof_res.data[0]
    _, _, tier_name = compute_aura_tier(profile.get("aura_points", 0))
    profile["aura_tier_name"] = tier_name

    interests_res = sb.table("user_interests").select("interest").eq("user_id", user_id).execute()
    profile["interests"] = [r["interest"] for r in (interests_res.data or [])]

    badges_res = sb.table("user_badges").select("earned_at, badges(*)").eq("user_id", user_id).execute()
    profile["badges"] = [
        {**r["badges"], "earned_at": r["earned_at"]}
        for r in (badges_res.data or [])
        if r.get("badges")
    ]

    return jsonify({"viber": profile}), 200
