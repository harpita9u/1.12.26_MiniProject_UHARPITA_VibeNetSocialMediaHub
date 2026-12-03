import logging
from app.services.supabase_client import get_supabase_admin

logger = logging.getLogger(__name__)

# Aura progression tiers: (min_points, level, color_hex, tier_name)
AURA_TIERS = [
    (0, 1, "#6366f1", "Indigo Spark"),
    (50, 2, "#3b82f6", "Electric Pulse"),
    (150, 3, "#06b6d4", "Cyan Horizon"),
    (350, 4, "#8b5cf6", "Astral Violet"),
    (700, 5, "#ec4899", "Nebula Rose"),
    (1200, 6, "#f59e0b", "Solar Zenith"),
]

ACTION_POINTS = {
    "create_thought": 15,
    "receive_echo": 4,
    "receive_reverberation": 6,
    "join_tribe": 10,
    "create_tribe": 25,
    "soul_link": 5,
    "thought_evolution": 12,
}


def compute_aura_tier(points: int) -> tuple[int, str, str]:
    level, color, name = 1, "#6366f1", "Indigo Spark"
    for threshold, lvl, col, tier_name in AURA_TIERS:
        if points >= threshold:
            level, color, name = lvl, col, tier_name
    return level, color, name


def award_aura(user_id: str, action_type: str, reference_id: str | None = None, description: str = "") -> dict | None:
    """Server-side Aura calculation with duplicate/spam prevention."""
    points = ACTION_POINTS.get(action_type, 0)
    if points <= 0 or not user_id:
        return None

    try:
        sb = get_supabase_admin()

        # Prevent duplicate awards for the exact same action_type + reference_id
        if reference_id:
            existing = (
                sb.table("aura_transactions")
                .select("id")
                .eq("user_id", user_id)
                .eq("action_type", action_type)
                .eq("reference_id", reference_id)
                .limit(1)
                .execute()
            )
            if existing.data:
                return None

        # Fetch current profile
        prof_res = sb.table("profiles").select("aura_points, aura_level").eq("id", user_id).limit(1).execute()
        if not prof_res.data:
            return None

        current_points = prof_res.data[0].get("aura_points", 0)
        new_points = current_points + points
        new_level, new_color, tier_name = compute_aura_tier(new_points)

        sb.table("aura_transactions").insert({
            "user_id": user_id,
            "action_type": action_type,
            "points": points,
            "reference_id": reference_id,
            "description": description or f"Earned {points} Aura for {action_type.replace('_', ' ')}",
        }).execute()

        sb.table("profiles").update({
            "aura_points": new_points,
            "aura_level": new_level,
            "aura_color": new_color,
        }).eq("id", user_id).execute()

        _check_and_award_badges(sb, user_id, new_points, action_type)

        return {
            "aura_points": new_points,
            "aura_level": new_level,
            "aura_color": new_color,
            "tier_name": tier_name,
        }
    except Exception as exc:
        logger.warning("Failed to award aura for %s (%s): %s", user_id, action_type, exc)
        return None


def _check_and_award_badges(sb, user_id: str, total_points: int, action_type: str):
    """Unlock eligible badges based on Aura thresholds and milestones."""
    badges_res = sb.table("badges").select("*").execute()
    if not badges_res.data:
        return

    owned_res = sb.table("user_badges").select("badge_id").eq("user_id", user_id).execute()
    owned_ids = {row["badge_id"] for row in (owned_res.data or [])}

    for badge in badges_res.data:
        if badge["id"] in owned_ids:
            continue
        slug = badge["slug"]
        should_unlock = False
        if slug == "first_thought" and action_type == "create_thought":
            should_unlock = True
        elif slug == "tribe_founder" and action_type == "create_tribe":
            should_unlock = True
        elif badge.get("threshold_points", 0) > 0 and total_points >= badge["threshold_points"] and badge["category"] == "aura":
            should_unlock = True
        elif slug == "connector" and action_type == "soul_link":
            follows_res = sb.table("follows").select("id", count="exact").eq("follower_id", user_id).execute()
            if (follows_res.count or 0) >= 5:
                should_unlock = True

        if should_unlock:
            try:
                sb.table("user_badges").insert({"user_id": user_id, "badge_id": badge["id"]}).execute()
            except Exception:
                pass
