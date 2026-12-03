import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

from app.services.ai_gateway import run_llm_task
from app.services.feed_service import get_personalized_feed
from app.services.recommendation_service import get_vibematch_suggestions
from app.services.sentiment_service import analyze_sentiment
from app.services.supabase_client import get_supabase_admin
from app.utils.error_handlers import AppError

SENTIMENT_DISCLAIMER = (
    "This is an automated estimate of text sentiment based on natural-language scoring, "
    "not a mental health or psychological assessment."
)


def get_companion_dashboard(user_id: str, consent: bool, provider: str = "gemini") -> dict:
    """
    Build the Vibe AI Personal Growth Companion dashboard strictly for the authenticated user.
    Requires explicit user consent before analysing personal activity.
    """
    sb = get_supabase_admin()
    prof_res = sb.table("profiles").select(
        "id, username, display_name, aura_points, aura_level, aura_color"
    ).eq("id", user_id).limit(1).execute()
    profile = prof_res.data[0] if prof_res.data else {"id": user_id, "display_name": "Viber"}

    if not consent:
        return {
            "consent_required": True,
            "profile": profile,
            "disclaimer": SENTIMENT_DISCLAIMER,
        }

    now = datetime.now(timezone.utc)
    week_cutoff = now - timedelta(days=7)
    month_cutoff = now - timedelta(days=30)

    # Fetch user's own Thoughts & Reverberations
    posts_res = (
        sb.table("posts")
        .select("id, title, caption, emotion_tag, sentiment_label, sentiment_score, created_at")
        .eq("author_id", user_id)
        .order("created_at", desc=True)
        .limit(100)
        .execute()
    )
    posts = posts_res.data or []
    post_ids = [p["id"] for p in posts]

    comments_res = (
        sb.table("comments")
        .select("id, post_id, content, sentiment_label, sentiment_score, created_at")
        .eq("author_id", user_id)
        .order("created_at", desc=True)
        .limit(100)
        .execute()
    )
    comments = comments_res.data or []

    # Engagement received on user's posts
    echo_dates = defaultdict(int)
    rev_received_dates = defaultdict(int)
    total_echoes = 0
    total_revs_received = 0
    if post_ids:
        r_res = sb.table("reactions").select("created_at").in_("post_id", post_ids).execute()
        for r in (r_res.data or []):
            total_echoes += 1
            echo_dates[r["created_at"][:10]] += 1
        c_res = sb.table("comments").select("created_at").in_("post_id", post_ids).eq("moderation_status", "approved").execute()
        for c in (c_res.data or []):
            total_revs_received += 1
            rev_received_dates[c["created_at"][:10]] += 1

    # 7-day weekly activity chart
    weekly_chart = []
    post_dates = Counter(p["created_at"][:10] for p in posts)
    comment_dates = Counter(c["created_at"][:10] for c in comments)
    for days_ago in range(6, -1, -1):
        day_str = (now - timedelta(days=days_ago)).strftime("%Y-%m-%d")
        weekly_chart.append({
            "date": day_str,
            "thoughts": post_dates.get(day_str, 0),
            "comments_written": comment_dates.get(day_str, 0),
            "engagement_received": echo_dates.get(day_str, 0) + rev_received_dates.get(day_str, 0),
        })

    # Mood & Sentiment Journal (posts + comments)
    weekly_sentiment = Counter({"Positive": 0, "Neutral": 0, "Negative": 0})
    monthly_sentiment = Counter({"Positive": 0, "Neutral": 0, "Negative": 0})
    journal_entries = []

    combined_items = []
    for p in posts:
        text = f"{p.get('title', '')} {p.get('caption', '')}".strip()
        label = p.get("sentiment_label") or analyze_sentiment(text)["label"]
        score = p.get("sentiment_score") if p.get("sentiment_score") is not None else analyze_sentiment(text)["score"]
        combined_items.append({
            "id": p["id"],
            "type": "Thought",
            "excerpt": (p.get("title") or p.get("caption", ""))[:120],
            "sentiment_label": label,
            "sentiment_score": score,
            "created_at": p["created_at"],
        })
    for c in comments:
        text = c.get("content", "")
        label = c.get("sentiment_label") or analyze_sentiment(text)["label"]
        score = c.get("sentiment_score") if c.get("sentiment_score") is not None else analyze_sentiment(text)["score"]
        combined_items.append({
            "id": c["id"],
            "type": "Reverberation",
            "excerpt": text[:120],
            "sentiment_label": label,
            "sentiment_score": score,
            "created_at": c["created_at"],
        })

    combined_items.sort(key=lambda x: x["created_at"], reverse=True)
    for item in combined_items:
        try:
            dt = datetime.fromisoformat(item["created_at"].replace("Z", "+00:00"))
        except Exception:
            dt = now
        lbl = item["sentiment_label"] if item["sentiment_label"] in ("Positive", "Neutral", "Negative") else "Neutral"
        if dt >= month_cutoff:
            monthly_sentiment[lbl] += 1
        if dt >= week_cutoff:
            weekly_sentiment[lbl] += 1
        if len(journal_entries) < 12:
            journal_entries.append(item)

    # Personal Growth Recommendations: Tribes, Vibers, Thoughts
    my_interests_res = sb.table("user_interests").select("interest").eq("user_id", user_id).execute()
    my_interests = [r["interest"].lower() for r in (my_interests_res.data or []) if r.get("interest")]

    joined_res = sb.table("tribe_members").select("tribe_id").eq("user_id", user_id).execute()
    joined_tribe_ids = {r["tribe_id"] for r in (joined_res.data or [])}

    all_tribes = sb.table("tribes").select("id, name, description, category, member_count").eq("is_private", False).limit(40).execute().data or []
    recommended_tribes = []
    for tr in all_tribes:
        if tr["id"] in joined_tribe_ids:
            continue
        blob = f"{tr.get('name', '')} {tr.get('description', '')} {tr.get('category', '')}".lower()
        matched = [intr for intr in my_interests if intr in blob]
        reason = (
            f"Matches your interest in {', '.join(matched[:2])}"
            if matched
            else f"Active {tr.get('category', 'General')} Tribe ({tr.get('member_count', 0)} Vibers)"
        )
        recommended_tribes.append({**tr, "score": len(matched) * 10 + tr.get("member_count", 0), "reason": reason})
    recommended_tribes.sort(key=lambda x: x["score"], reverse=True)

    recommended_vibers = get_vibematch_suggestions(user_id, limit=4)
    recommended_thoughts = get_personalized_feed(user_id, limit=4, offset=0)

    # Daily Vibe Report (AI-assisted summary grounded strictly in real metrics)
    weekly_thoughts_count = sum(d["thoughts"] for d in weekly_chart)
    weekly_comments_count = sum(d["comments_written"] for d in weekly_chart)
    daily_report = {
        "summary_text": None,
        "provider": None,
        "error": None,
        "metrics": {
            "total_thoughts": len(posts),
            "total_comments": len(comments),
            "weekly_thoughts": weekly_thoughts_count,
            "weekly_comments": weekly_comments_count,
            "total_echoes_received": total_echoes,
            "total_reverberations_received": total_revs_received,
            "aura_points": profile.get("aura_points", 0),
            "aura_level": profile.get("aura_level", 1),
        },
    }

    try:
        prompt = (
            f"Write a warm, concise 2-3 sentence Daily Vibe Report for {profile.get('display_name', 'Viber')}.\n"
            f"Use ONLY these verified metrics (never invent numbers):\n"
            f"- Aura Points: {profile.get('aura_points', 0)} (Level {profile.get('aura_level', 1)})\n"
            f"- Total Thoughts: {len(posts)} ({weekly_thoughts_count} this week)\n"
            f"- Reverberations written this week: {weekly_comments_count}\n"
            f"- Echoes received: {total_echoes}, Reverberations received: {total_revs_received}\n"
            f"- Weekly text sentiment estimate: Positive={weekly_sentiment['Positive']}, Neutral={weekly_sentiment['Neutral']}, Negative={weekly_sentiment['Negative']}\n"
            f"- Interests: {', '.join(my_interests[:5]) if my_interests else 'none listed yet'}"
        )
        ai_res = run_llm_task(
            prompt=prompt,
            system_instruction="You are Vibe AI, a supportive Personal Growth Companion. Reference only the provided facts.",
            preferred_provider=provider,
            feature="companion_daily_report",
            user_id=user_id,
            temperature=0.6,
            max_tokens=220,
        )
        daily_report["summary_text"] = ai_res["text"]
        daily_report["provider"] = f"{ai_res['provider']} ({ai_res['model']})"
    except AppError as exc:
        daily_report["error"] = exc.message

    return {
        "consent_required": False,
        "profile": profile,
        "daily_report": daily_report,
        "weekly_chart": weekly_chart,
        "sentiment_journal": {
            "weekly_trends": dict(weekly_sentiment),
            "monthly_trends": dict(monthly_sentiment),
            "entries": journal_entries,
            "disclaimer": SENTIMENT_DISCLAIMER,
        },
        "growth_recommendations": {
            "tribes": recommended_tribes[:4],
            "vibers": recommended_vibers,
            "thoughts": recommended_thoughts,
        },
    }


def generate_smart_replies(user_id: str, target_text: str, context_type: str = "comment", provider: str = "groq") -> dict:
    """Generate 3 contextual reply suggestions for a comment or direct message."""
    prompt = (
        f"Context type: {context_type}\n"
        f"Incoming text to reply to:\n\"{target_text[:1000]}\"\n\n"
        "Generate 3 distinct, natural, helpful reply suggestions (e.g. supportive, curious, concise). "
        "Respond ONLY with a valid JSON array of 3 strings."
    )
    ai_res = run_llm_task(
        prompt=prompt,
        system_instruction="You are Vibe AI Smart Reply Assistant. Return ONLY a JSON array of 3 short strings.",
        preferred_provider=provider,
        feature="smart_reply_assistant",
        user_id=user_id,
        temperature=0.7,
        max_tokens=300,
    )
    suggestions = []
    match = re.search(r"\[.*\]", ai_res["text"], re.DOTALL)
    if match:
        try:
            parsed = json.loads(match.group(0))
            if isinstance(parsed, list):
                suggestions = [str(s).strip() for s in parsed if str(s).strip()][:3]
        except Exception:
            pass
    if not suggestions:
        lines = [ln.strip("-•123. ") for ln in ai_res["text"].splitlines() if ln.strip()]
        suggestions = lines[:3]

    return {
        "suggestions": suggestions,
        "provider": ai_res["provider"],
        "model": ai_res["model"],
    }


def generate_icebreakers(user_id: str, target_user_id: str | None = None, provider: str = "gemini") -> dict:
    """Generate personalized conversation starters based on shared interests."""
    sb = get_supabase_admin()
    my_int_res = sb.table("user_interests").select("interest").eq("user_id", user_id).execute()
    my_interests = [r["interest"] for r in (my_int_res.data or []) if r.get("interest")]

    target_name = "a fellow Viber"
    shared_interests = []
    target_interests = []

    if target_user_id:
        p_res = sb.table("profiles").select("display_name, username").eq("id", target_user_id).limit(1).execute()
        if p_res.data:
            target_name = p_res.data[0].get("display_name") or p_res.data[0].get("username")
        t_int_res = sb.table("user_interests").select("interest").eq("user_id", target_user_id).execute()
        target_interests = [r["interest"] for r in (t_int_res.data or []) if r.get("interest")]
        my_set = {i.lower() for i in my_interests}
        shared_interests = [i for i in target_interests if i.lower() in my_set]

    topic_context = shared_interests or my_interests or target_interests or ["technology", "learning", "creative projects"]
    prompt = (
        f"Target Viber: {target_name}\n"
        f"Shared/Relevant Interests: {', '.join(topic_context[:6])}\n\n"
        "Generate 4 thoughtful, friendly conversation icebreaker questions to start a genuine discussion. "
        "Respond ONLY with a valid JSON array of 4 strings."
    )
    ai_res = run_llm_task(
        prompt=prompt,
        system_instruction="You are Vibe AI Conversation Icebreaker Coach. Return ONLY a JSON array of 4 strings.",
        preferred_provider=provider,
        feature="conversation_icebreakers",
        user_id=user_id,
        temperature=0.75,
        max_tokens=350,
    )
    icebreakers = []
    match = re.search(r"\[.*\]", ai_res["text"], re.DOTALL)
    if match:
        try:
            parsed = json.loads(match.group(0))
            if isinstance(parsed, list):
                icebreakers = [str(s).strip() for s in parsed if str(s).strip()][:4]
        except Exception:
            pass
    if not icebreakers:
        lines = [ln.strip("-•1234. ") for ln in ai_res["text"].splitlines() if ln.strip()]
        icebreakers = lines[:4]

    return {
        "icebreakers": icebreakers,
        "shared_interests": shared_interests,
        "target_name": target_name,
        "provider": ai_res["provider"],
        "model": ai_res["model"],
    }
