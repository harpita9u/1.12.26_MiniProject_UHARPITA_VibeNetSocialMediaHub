from collections import Counter, defaultdict
from datetime import datetime, timezone, timedelta
from app.services.supabase_client import get_supabase_admin
from app.services.ai_gateway import run_llm_task
from app.utils.error_handlers import AppError


def get_creator_insights(user_id: str, include_ai_suggestions: bool = True) -> dict:
    """
    AI FEATURE 6 – AI Creator Insights.
    Computes real analytics from stored Supabase data (never fabricates statistics).
    """
    sb = get_supabase_admin()

    # Fetch user's posts
    posts_res = (
        sb.table("posts")
        .select("*")
        .eq("author_id", user_id)
        .order("created_at", desc=True)
        .execute()
    )
    posts = posts_res.data or []
    post_ids = [p["id"] for p in posts]

    # Followers count
    followers_res = sb.table("follows").select("id", count="exact").eq("following_id", user_id).execute()
    follower_count = followers_res.count or 0

    total_echoes = 0
    total_reverberations = 0
    post_echo_map = defaultdict(int)
    post_comment_map = defaultdict(int)

    if post_ids:
        react_res = sb.table("reactions").select("post_id").in_("post_id", post_ids).execute()
        for r in (react_res.data or []):
            post_echo_map[r["post_id"]] += 1
            total_echoes += 1

        comm_res = sb.table("comments").select("post_id").in_("post_id", post_ids).eq("moderation_status", "approved").execute()
        for c in (comm_res.data or []):
            post_comment_map[c["post_id"]] += 1
            total_reverberations += 1

    total_thoughts = len(posts)
    avg_engagement = round((total_echoes + total_reverberations) / total_thoughts, 2) if total_thoughts > 0 else 0.0

    # Sentiment distribution (AI estimates stored on posts)
    sentiment_counts = Counter(p.get("sentiment_label", "Neutral") for p in posts)
    emotion_engagement = defaultdict(int)
    weekly_cutoff = datetime.now(timezone.utc) - timedelta(days=7)
    weekly_thoughts = 0

    # Performance over time (grouped by date)
    daily_series = defaultdict(lambda: {"thoughts": 0, "echoes": 0, "reverberations": 0})
    enriched_top = []

    for p in posts:
        pid = p["id"]
        echoes = post_echo_map[pid]
        revs = post_comment_map[pid]
        emotion = p.get("emotion_tag", "Curiosity")
        emotion_engagement[emotion] += echoes + revs

        date_key = p["created_at"][:10]
        daily_series[date_key]["thoughts"] += 1
        daily_series[date_key]["echoes"] += echoes
        daily_series[date_key]["reverberations"] += revs

        try:
            dt = datetime.fromisoformat(p["created_at"].replace("Z", "+00:00"))
            if dt >= weekly_cutoff:
                weekly_thoughts += 1
        except Exception:
            pass

        enriched_top.append({
            "id": pid,
            "title": p.get("title") or p.get("caption", "")[:60],
            "emotion_tag": emotion,
            "sentiment_label": p.get("sentiment_label", "Neutral"),
            "echoes": echoes,
            "reverberations": revs,
            "total_engagement": echoes + revs,
            "created_at": p["created_at"],
        })

    enriched_top.sort(key=lambda x: x["total_engagement"], reverse=True)
    timeline = [
        {"date": d, **vals}
        for d, vals in sorted(daily_series.items())
    ][-14:]

    insights_payload = {
        "summary": {
            "total_thoughts": total_thoughts,
            "weekly_thoughts": weekly_thoughts,
            "total_echoes": total_echoes,
            "total_reverberations": total_reverberations,
            "follower_count": follower_count,
            "avg_engagement_per_thought": avg_engagement,
        },
        "sentiment_distribution": {
            "Positive": sentiment_counts.get("Positive", 0),
            "Neutral": sentiment_counts.get("Neutral", 0),
            "Negative": sentiment_counts.get("Negative", 0),
            "is_ai_estimate": True,
        },
        "emotion_performance": dict(emotion_engagement),
        "top_thoughts": enriched_top[:5],
        "timeline": timeline,
        "ai_suggestions": None,
        "ai_suggestions_error": None,
    }

    if include_ai_suggestions and total_thoughts > 0:
        try:
            prompt = (
                "Based ONLY on these real creator metrics from VibeNet, provide 3 concise, actionable content strategy tips:\n"
                f"- Total Thoughts: {total_thoughts} (this week: {weekly_thoughts})\n"
                f"- Total Echoes: {total_echoes}, Total Reverberations: {total_reverberations}\n"
                f"- Followers (Soul Links): {follower_count}\n"
                f"- Engagement by Emotion Tag: {dict(emotion_engagement)}\n"
                f"- Sentiment distribution: {dict(sentiment_counts)}\n"
                "Return 3 bullet points."
            )
            ai_res = run_llm_task(
                prompt=prompt,
                system_instruction="You are VibeNet Creator Coach. Only reference the provided metrics; never invent numbers.",
                preferred_provider="gemini",
                feature="creator_insights",
                user_id=user_id,
                temperature=0.5,
                max_tokens=350,
            )
            insights_payload["ai_suggestions"] = ai_res["text"]
            insights_payload["ai_provider"] = ai_res["provider"]
        except AppError as exc:
            insights_payload["ai_suggestions_error"] = exc.message

    return insights_payload
