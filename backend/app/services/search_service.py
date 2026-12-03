import logging
from app.services.supabase_client import get_supabase_admin
from app.services.embedding_service import generate_embedding
from app.services.post_service import enrich_posts

logger = logging.getLogger(__name__)


def smart_search(
    query: str,
    tab: str = "all",
    emotion_tag: str | None = None,
    user_id: str | None = None,
    limit: int = 20,
) -> dict:
    """
    AI FEATURE 7 – Smart AI Search.
    Combines semantic pgvector retrieval (SentenceTransformers all-MiniLM-L6-v2)
    with lexical keyword matching across Posts (Thoughts), Vibers, Tribes, and Hashtags.
    """
    sb = get_supabase_admin()
    cleaned = (query or "").strip()
    if not cleaned:
        return {"posts": [], "people": [], "tribes": [], "hashtags": [], "search_mode": "empty"}

    # Save search history for authenticated Viber
    if user_id:
        try:
            sb.table("search_history").insert({
                "user_id": user_id,
                "query": cleaned,
                "search_type": tab,
            }).execute()
        except Exception:
            pass

    results = {"posts": [], "people": [], "tribes": [], "hashtags": [], "search_mode": "lexical"}

    # 1. Posts (Semantic pgvector + lexical fallback)
    if tab in ("all", "posts"):
        posts_map = {}
        relevance_reasons = {}

        # Semantic retrieval via pgvector RPC
        query_vec = generate_embedding(cleaned)
        if query_vec is not None:
            try:
                rpc_res = sb.rpc("match_posts", {
                    "query_embedding": query_vec,
                    "match_threshold": 0.20,
                    "match_count": limit,
                }).execute()
                matched_rows = rpc_res.data or []
                if matched_rows:
                    results["search_mode"] = "semantic_pgvector"
                    matched_ids = [r["post_id"] for r in matched_rows]
                    sim_map = {r["post_id"]: r["similarity"] for r in matched_rows}
                    p_res = sb.table("posts").select("*").in_("id", matched_ids).eq("moderation_status", "approved").execute()
                    for p in (p_res.data or []):
                        posts_map[p["id"]] = p
                        sim_pct = int(round(sim_map.get(p["id"], 0.5) * 100))
                        relevance_reasons[p["id"]] = f"Semantic match ({sim_pct}% conceptual similarity)"
            except Exception as exc:
                logger.warning("pgvector RPC match_posts unavailable (%s); using lexical search.", exc)

        # Lexical / keyword search (also augments semantic search)
        words = [w.strip("#@,.!?").lower() for w in cleaned.split() if len(w.strip("#@,.!?")) >= 2]
        lex_query = sb.table("posts").select("*").eq("moderation_status", "approved")
        if emotion_tag:
            lex_query = lex_query.eq("emotion_tag", emotion_tag)
        lex_res = lex_query.order("created_at", desc=True).limit(100).execute()
        for p in (lex_res.data or []):
            text_blob = f"{p.get('title', '')} {p.get('caption', '')}".lower()
            matched_words = [w for w in words if w in text_blob]
            if matched_words or cleaned.lower() in text_blob:
                if p["id"] not in posts_map:
                    posts_map[p["id"]] = p
                    relevance_reasons[p["id"]] = f"Matched keywords: {', '.join(matched_words[:3])}"

        candidate_posts = list(posts_map.values())
        if emotion_tag:
            candidate_posts = [p for p in candidate_posts if p.get("emotion_tag") == emotion_tag]

        enriched_posts = enrich_posts(candidate_posts, user_id)
        for ep in enriched_posts:
            ep["relevance_reason"] = relevance_reasons.get(ep["id"], "Relevant Thought")
        results["posts"] = enriched_posts[:limit]

    # 2. People (Vibers)
    if tab in ("all", "people"):
        people_res = (
            sb.table("profiles")
            .select("id, username, display_name, bio, avatar_url, aura_points, aura_level, aura_color")
            .eq("is_suspended", False)
            .limit(80)
            .execute()
        )
        words = [w.lower() for w in cleaned.split() if len(w) >= 2]
        matched_people = []
        for person in (people_res.data or []):
            blob = f"{person.get('username', '')} {person.get('display_name', '')} {person.get('bio', '')}".lower()
            if cleaned.lower() in blob or any(w in blob for w in words):
                matched_people.append(person)
        results["people"] = matched_people[:limit]

    # 3. Tribes
    if tab in ("all", "tribes"):
        tribes_res = sb.table("tribes").select("*").eq("is_private", False).limit(80).execute()
        words = [w.lower() for w in cleaned.split() if len(w) >= 2]
        matched_tribes = []
        for tribe in (tribes_res.data or []):
            blob = f"{tribe.get('name', '')} {tribe.get('description', '')} {tribe.get('category', '')}".lower()
            if cleaned.lower() in blob or any(w in blob for w in words):
                matched_tribes.append(tribe)
        results["tribes"] = matched_tribes[:limit]

    # 4. Hashtags
    if tab in ("all", "hashtags"):
        tags_res = sb.table("hashtags").select("*").order("usage_count", desc=True).limit(100).execute()
        q_clean = cleaned.lstrip("#").lower()
        words = [w.lstrip("#").lower() for w in cleaned.split() if len(w) >= 2]
        matched_tags = [
            t for t in (tags_res.data or [])
            if q_clean in t["tag"].lower() or any(w in t["tag"].lower() for w in words)
        ]
        results["hashtags"] = matched_tags[:limit]

    return results
