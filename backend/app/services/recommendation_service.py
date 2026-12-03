from collections import defaultdict
from app.services.supabase_client import get_supabase_admin
from app.services.post_service import enrich_posts


def get_vibematch_suggestions(user_id: str, limit: int = 10) -> list[dict]:
    """
    AI FEATURE 4 – VibeMatch: AI People Discovery.
    Computes similarity between the current Viber and other Vibers using:
    - Shared interests (Jaccard + overlap count)
    - Common Tribe memberships
    - Mutual Soul Links (connections)
    Never exposes private profile info or private interactions.
    """
    sb = get_supabase_admin()

    # Current user's follows
    my_follows_res = sb.table("follows").select("following_id").eq("follower_id", user_id).execute()
    my_following = {r["following_id"] for r in (my_follows_res.data or [])}

    # Current user's interests
    my_int_res = sb.table("user_interests").select("interest").eq("user_id", user_id).execute()
    my_interests = {r["interest"].strip().lower() for r in (my_int_res.data or []) if r.get("interest")}

    # Current user's tribes
    my_tribes_res = sb.table("tribe_members").select("tribe_id").eq("user_id", user_id).execute()
    my_tribes = {r["tribe_id"] for r in (my_tribes_res.data or [])}

    # Fetch candidate profiles (public fields only)
    profiles_res = (
        sb.table("profiles")
        .select("id, username, display_name, bio, avatar_url, aura_points, aura_level, aura_color")
        .neq("id", user_id)
        .eq("is_suspended", False)
        .limit(100)
        .execute()
    )
    candidates = [p for p in (profiles_res.data or []) if p["id"] not in my_following]
    if not candidates:
        return []

    cand_ids = [c["id"] for c in candidates]

    # Candidate interests
    cand_interests_map = defaultdict(set)
    int_res = sb.table("user_interests").select("user_id, interest").in_("user_id", cand_ids).execute()
    for row in (int_res.data or []):
        if row.get("interest"):
            cand_interests_map[row["user_id"]].add(row["interest"].strip().lower())

    # Candidate tribes
    cand_tribes_map = defaultdict(set)
    tr_res = sb.table("tribe_members").select("user_id, tribe_id, tribes(name)").in_("user_id", cand_ids).execute()
    tribe_names = {}
    for row in (tr_res.data or []):
        cand_tribes_map[row["user_id"]].add(row["tribe_id"])
        if row.get("tribes") and row["tribes"].get("name"):
            tribe_names[row["tribe_id"]] = row["tribes"]["name"]

    # Mutual connections: followers of candidate who are also followed by current user
    mutual_map = defaultdict(int)
    if my_following:
        f_res = (
            sb.table("follows")
            .select("follower_id, following_id")
            .in_("following_id", cand_ids)
            .in_("follower_id", list(my_following))
            .execute()
        )
        for row in (f_res.data or []):
            mutual_map[row["following_id"]] += 1

    matches = []
    for cand in candidates:
        cid = cand["id"]
        c_interests = cand_interests_map.get(cid, set())
        c_tribes = cand_tribes_map.get(cid, set())

        shared_interests = sorted(my_interests.intersection(c_interests))
        common_tribe_ids = my_tribes.intersection(c_tribes)
        common_tribes = [tribe_names.get(tid, "Shared Tribe") for tid in common_tribe_ids]
        mutual_count = mutual_map.get(cid, 0)

        # Weighted similarity score
        union_len = len(my_interests.union(c_interests)) or 1
        jaccard = len(shared_interests) / union_len
        score = (
            len(shared_interests) * 25.0
            + jaccard * 30.0
            + len(common_tribe_ids) * 20.0
            + mutual_count * 12.0
            + min(cand.get("aura_points", 0) / 100.0, 5.0)
        )

        reasons = []
        if shared_interests:
            reasons.append(f"Shared interests: {', '.join(shared_interests[:3])}")
        if common_tribes:
            reasons.append(f"Common Tribes: {', '.join(common_tribes[:2])}")
        if mutual_count > 0:
            reasons.append(f"{mutual_count} mutual Soul Link{'s' if mutual_count > 1 else ''}")
        if not reasons:
            reasons.append("Active Viber in the community")

        matches.append({
            "viber": cand,
            "match_score": round(score, 2),
            "shared_interests": shared_interests,
            "common_tribes": common_tribes,
            "mutual_connections": mutual_count,
            "explanation": " • ".join(reasons),
        })

    matches.sort(key=lambda m: m["match_score"], reverse=True)
    return matches[:limit]


def get_thought_evolution(post_id: str, current_user_id: str | None = None) -> dict:
    """
    Thought Evolution:
    Finds derivative Thoughts (children with parent_post_id = post_id),
    parent Thought if any, and related Thoughts sharing hashtags or emotion_tag.
    """
    sb = get_supabase_admin()
    post_res = sb.table("posts").select("*").eq("id", post_id).limit(1).execute()
    if not post_res.data:
        return {"derivatives": [], "related": [], "parent": None}

    target = post_res.data[0]

    # Direct derivative thoughts
    deriv_res = (
        sb.table("posts")
        .select("*")
        .eq("parent_post_id", post_id)
        .eq("moderation_status", "approved")
        .order("created_at", desc=True)
        .limit(10)
        .execute()
    )
    derivatives = enrich_posts(deriv_res.data or [], current_user_id)

    # Parent thought
    parent = None
    if target.get("parent_post_id"):
        p_res = sb.table("posts").select("*").eq("id", target["parent_post_id"]).limit(1).execute()
        if p_res.data:
            parent = enrich_posts(p_res.data, current_user_id)[0]

    # Related thoughts by emotion_tag or hashtags
    rel_res = (
        sb.table("posts")
        .select("*")
        .eq("moderation_status", "approved")
        .eq("emotion_tag", target.get("emotion_tag", "Curiosity"))
        .neq("id", post_id)
        .order("created_at", desc=True)
        .limit(8)
        .execute()
    )
    related = enrich_posts(rel_res.data or [], current_user_id)

    return {
        "parent": parent,
        "derivatives": derivatives,
        "related": related,
    }
