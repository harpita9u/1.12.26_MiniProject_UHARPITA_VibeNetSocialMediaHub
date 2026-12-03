from collections import defaultdict
from app.services.supabase_client import get_supabase_admin


def enrich_posts(posts: list[dict], current_user_id: str | None = None) -> list[dict]:
    """Attach author profile, media, hashtags, reactions, comment counts, and tribe info to posts."""
    if not posts:
        return []

    sb = get_supabase_admin()
    post_ids = [p["id"] for p in posts]
    author_ids = list({p["author_id"] for p in posts if p.get("author_id")})
    tribe_ids = list({p["tribe_id"] for p in posts if p.get("tribe_id")})

    # Fetch authors
    authors_map = {}
    if author_ids:
        res = sb.table("profiles").select(
            "id, username, display_name, avatar_url, aura_points, aura_level, aura_color"
        ).in_("id", author_ids).execute()
        authors_map = {a["id"]: a for a in (res.data or [])}

    # Fetch tribes
    tribes_map = {}
    if tribe_ids:
        res = sb.table("tribes").select("id, name, slug, category").in_("id", tribe_ids).execute()
        tribes_map = {t["id"]: t for t in (res.data or [])}

    # Fetch media
    media_map = defaultdict(list)
    media_res = sb.table("post_media").select("post_id, media_url, media_type").in_("post_id", post_ids).execute()
    for m in (media_res.data or []):
        media_map[m["post_id"]].append(m)

    # Fetch hashtags
    hashtags_map = defaultdict(list)
    ph_res = sb.table("post_hashtags").select("post_id, hashtags(tag)").in_("post_id", post_ids).execute()
    for row in (ph_res.data or []):
        tag_obj = row.get("hashtags")
        if tag_obj and tag_obj.get("tag"):
            hashtags_map[row["post_id"]].append(tag_obj["tag"])

    # Fetch reactions (Echoes)
    reaction_counts = defaultdict(lambda: defaultdict(int))
    user_reactions = defaultdict(list)
    react_res = sb.table("reactions").select("post_id, user_id, reaction_type").in_("post_id", post_ids).execute()
    for r in (react_res.data or []):
        pid = r["post_id"]
        rtype = r["reaction_type"]
        reaction_counts[pid][rtype] += 1
        if current_user_id and r["user_id"] == current_user_id:
            user_reactions[pid].append(rtype)

    # Fetch comment counts (Reverberations)
    comment_counts = defaultdict(int)
    comm_res = (
        sb.table("comments")
        .select("post_id")
        .in_("post_id", post_ids)
        .eq("moderation_status", "approved")
        .execute()
    )
    for c in (comm_res.data or []):
        comment_counts[c["post_id"]] += 1

    # Fetch Thought Evolution derivatives count
    evolution_counts = defaultdict(int)
    evo_res = (
        sb.table("posts")
        .select("parent_post_id")
        .in_("parent_post_id", post_ids)
        .eq("moderation_status", "approved")
        .execute()
    )
    for e in (evo_res.data or []):
        if e.get("parent_post_id"):
            evolution_counts[e["parent_post_id"]] += 1

    enriched = []
    for p in posts:
        pid = p["id"]
        counts = dict(reaction_counts[pid])
        total_echoes = sum(counts.values())
        enriched.append({
            **p,
            "author": authors_map.get(p.get("author_id"), {}),
            "tribe": tribes_map.get(p.get("tribe_id")) if p.get("tribe_id") else None,
            "media": media_map.get(pid, []),
            "hashtags": hashtags_map.get(pid, []),
            "echo_counts": counts,
            "total_echoes": total_echoes,
            "user_echoes": user_reactions.get(pid, []),
            "reverberation_count": comment_counts.get(pid, 0),
            "evolution_count": evolution_counts.get(pid, 0),
        })

    return enriched
