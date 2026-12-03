from datetime import datetime, timezone, timedelta
import math
from app.services.supabase_client import get_supabase_admin
from app.services.post_service import enrich_posts


def _hours_since(iso_timestamp: str) -> float:
    try:
        dt = datetime.fromisoformat(iso_timestamp.replace("Z", "+00:00"))
        delta = datetime.now(timezone.utc) - dt
        return max(delta.total_seconds() / 3600.0, 0.1)
    except Exception:
        return 24.0


def get_trending_thoughts(current_user_id: str | None = None, limit: int = 15) -> list[dict]:
    """
    Trending Realms algorithm:
    Ranks Thoughts from the last 24 hours (with fallback to 72h if quiet) using:
    - Echoes (weight 1.5)
    - Reverberations (weight 2.5 - higher engagement quality)
    - Shares (weight 3.0)
    - Time decay factor: 1 / (hours_old + 2)^1.3
    """
    sb = get_supabase_admin()
    cutoff = (datetime.now(timezone.utc) - timedelta(hours=24)).isoformat()

    res = (
        sb.table("posts")
        .select("*")
        .eq("moderation_status", "approved")
        .gte("created_at", cutoff)
        .order("created_at", desc=True)
        .limit(100)
        .execute()
    )
    posts = res.data or []
    if len(posts) < 5:
        fallback_cutoff = (datetime.now(timezone.utc) - timedelta(hours=72)).isoformat()
        res = (
            sb.table("posts")
            .select("*")
            .eq("moderation_status", "approved")
            .gte("created_at", fallback_cutoff)
            .order("created_at", desc=True)
            .limit(100)
            .execute()
        )
        posts = res.data or []

    enriched = enrich_posts(posts, current_user_id)
    for item in enriched:
        hours = _hours_since(item["created_at"])
        engagement = (
            item["total_echoes"] * 1.5
            + item["reverberation_count"] * 2.5
            + item.get("share_count", 0) * 3.0
        )
        score = (engagement + 1.0) / math.pow(hours + 2.0, 1.3)
        item["trending_score"] = round(score, 4)

    enriched.sort(key=lambda x: x["trending_score"], reverse=True)
    return enriched[:limit]


def get_personalized_feed(user_id: str, limit: int = 25, offset: int = 0) -> list[dict]:
    """
    AI FEATURE 2: Personalized AI Feed.
    Transparent scoring-based recommendation using real user signals:
    - Followed Vibers (+35)
    - Joined Tribes (+25)
    - Matching user interests vs hashtags/caption (+15 per match)
    - Previously reacted/commented categories & emotion tags (+10)
    - Recency & engagement quality
    - Explains why each Thought was recommended (never fabricates history).
    """
    sb = get_supabase_admin()

    # Gather user signals
    follows_res = sb.table("follows").select("following_id").eq("follower_id", user_id).execute()
    following_ids = {r["following_id"] for r in (follows_res.data or [])}

    tribes_res = sb.table("tribe_members").select("tribe_id").eq("user_id", user_id).execute()
    joined_tribe_ids = {r["tribe_id"] for r in (tribes_res.data or [])}

    interests_res = sb.table("user_interests").select("interest").eq("user_id", user_id).execute()
    user_interests = {r["interest"].lower() for r in (interests_res.data or [])}

    # Recent positive interactions (reacted posts)
    liked_res = sb.table("reactions").select("post_id").eq("user_id", user_id).limit(50).execute()
    liked_post_ids = {r["post_id"] for r in (liked_res.data or [])}

    preferred_emotions = set()
    if liked_post_ids:
        lp_res = sb.table("posts").select("emotion_tag").in_("id", list(liked_post_ids)).execute()
        preferred_emotions = {r["emotion_tag"] for r in (lp_res.data or []) if r.get("emotion_tag")}

    # Candidate posts (exclude blocked/flagged unless own)
    posts_res = (
        sb.table("posts")
        .select("*")
        .eq("moderation_status", "approved")
        .order("created_at", desc=True)
        .limit(120)
        .execute()
    )
    candidates = posts_res.data or []
    enriched = enrich_posts(candidates, user_id)

    scored = []
    seen_authors_count = {}
    for post in enriched:
        # Respect private tribe visibility
        tribe = post.get("tribe")
        if tribe and post.get("tribe_id") not in joined_tribe_ids:
            # Check if tribe is private
            t_res = sb.table("tribes").select("is_private").eq("id", post["tribe_id"]).limit(1).execute()
            if t_res.data and t_res.data[0].get("is_private"):
                continue

        reasons = []
        score = 0.0

        author_id = post.get("author_id")
        if author_id in following_ids:
            score += 35.0
            reasons.append("From a Viber in your Soul Links")

        if post.get("tribe_id") and post["tribe_id"] in joined_tribe_ids:
            score += 25.0
            tribe_name = tribe.get("name", "your Tribe") if tribe else "your Tribe"
            reasons.append(f"From {tribe_name}")

        # Interest matching
        post_tags = {t.lower() for t in post.get("hashtags", [])}
        caption_lower = (post.get("caption") or "").lower()
        matched_interests = [
            intr for intr in user_interests
            if intr in post_tags or intr in caption_lower
        ]
        if matched_interests:
            score += min(len(matched_interests) * 15.0, 45.0)
            reasons.append(f"Matches your interest in {', '.join(matched_interests[:2])}")

        if post.get("emotion_tag") in preferred_emotions:
            score += 10.0
            reasons.append(f"Matches your {post['emotion_tag']} vibe")

        # Engagement & freshness
        hours = _hours_since(post["created_at"])
        engagement = post["total_echoes"] * 1.2 + post["reverberation_count"] * 2.0
        freshness = 20.0 / math.pow(hours + 1.0, 0.7)
        score += freshness + min(engagement, 25.0)

        # Diversity penalty so one author doesn't dominate
        count_for_author = seen_authors_count.get(author_id, 0)
        if count_for_author > 0:
            score -= count_for_author * 8.0
        seen_authors_count[author_id] = count_for_author + 1

        if not reasons:
            if engagement >= 3:
                reasons.append("Popular Thought in VibeNet")
            else:
                reasons.append("Fresh Thought from the community")

        post["recommendation_score"] = round(score, 2)
        post["recommendation_reason"] = " • ".join(reasons[:2])
        scored.append(post)

    scored.sort(key=lambda x: x["recommendation_score"], reverse=True)
    return scored[offset : offset + limit]
