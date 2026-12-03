import uuid
from flask import Blueprint, jsonify, request, g
from app.middleware.auth_middleware import require_auth, optional_auth
from app.services.supabase_client import get_supabase_admin
from app.services.post_service import enrich_posts
from app.services.feed_service import get_personalized_feed, get_trending_thoughts
from app.services.recommendation_service import get_thought_evolution
from app.services.moderation_service import moderate_content
from app.services.sentiment_service import analyze_sentiment
from app.services.embedding_service import store_post_embedding
from app.services.gamification_service import award_aura
from app.utils.validators import (
    require_uuid,
    validate_non_empty_text,
    validate_emotion_tag,
    extract_hashtags,
    validate_image_filename,
)
from app.utils.error_handlers import AppError

post_bp = Blueprint("posts", __name__, url_prefix="/api")


@post_bp.get("/feed")
@require_auth
def get_feed():
    limit = min(int(request.args.get("limit", 25)), 50)
    offset = max(int(request.args.get("offset", 0)), 0)
    thoughts = get_personalized_feed(g.user_id, limit=limit, offset=offset)
    return jsonify({"thoughts": thoughts}), 200


@post_bp.get("/trending")
@optional_auth
def get_trending():
    limit = min(int(request.args.get("limit", 15)), 30)
    thoughts = get_trending_thoughts(g.user_id, limit=limit)
    return jsonify({"trending": thoughts}), 200


@post_bp.get("/posts")
@optional_auth
def list_posts():
    sb = get_supabase_admin()
    limit = min(int(request.args.get("limit", 25)), 50)
    emotion = request.args.get("emotion_tag")
    hashtag = request.args.get("hashtag")

    query = sb.table("posts").select("*").eq("moderation_status", "approved")
    if emotion:
        query = query.eq("emotion_tag", validate_emotion_tag(emotion))
    res = query.order("created_at", desc=True).limit(limit).execute()
    posts = res.data or []
    enriched = enrich_posts(posts, g.user_id)

    if hashtag:
        clean_tag = hashtag.lstrip("#").lower()
        enriched = [p for p in enriched if clean_tag in p.get("hashtags", [])]

    return jsonify({"thoughts": enriched}), 200


@post_bp.post("/posts")
@require_auth
def create_post():
    data = request.get_json(silent=True) or {}
    caption = validate_non_empty_text(data.get("caption", ""), "caption", 3000)
    title = str(data.get("title", "")).strip()[:160]
    emotion_tag = validate_emotion_tag(data.get("emotion_tag", "Curiosity"))
    tribe_id = require_uuid(data["tribe_id"], "tribe_id") if data.get("tribe_id") else None
    parent_post_id = require_uuid(data["parent_post_id"], "parent_post_id") if data.get("parent_post_id") else None
    image_url = str(data.get("image_url", "")).strip()[:500]
    explicit_tags = data.get("hashtags", [])

    # AI Feature 3: Content Moderation
    mod_text = f"{title}\n{caption}".strip()
    mod_result = moderate_content(mod_text, target_type="post", user_id=g.user_id)
    if mod_result["status"] == "blocked":
        raise AppError(
            mod_result["reason"] or "Your Thought was blocked by VibeNet safety policy.",
            422,
            "CONTENT_BLOCKED",
            details=mod_result,
        )

    # AI Feature 5: Sentiment Analysis (AI estimate)
    sentiment = analyze_sentiment(mod_text)

    sb = get_supabase_admin()
    insert_payload = {
        "author_id": g.user_id,
        "tribe_id": tribe_id,
        "parent_post_id": parent_post_id,
        "title": title,
        "caption": caption,
        "emotion_tag": emotion_tag,
        "sentiment_label": sentiment["label"],
        "sentiment_score": sentiment["score"],
        "moderation_status": mod_result["status"],
        "moderation_reason": mod_result["reason"],
    }
    post_res = sb.table("posts").insert(insert_payload).execute()
    if not post_res.data:
        raise AppError("Failed to create Thought", 500, "DB_ERROR")
    new_post = post_res.data[0]
    post_id = new_post["id"]

    # Attach image if provided
    if image_url:
        sb.table("post_media").insert({
            "post_id": post_id,
            "media_url": image_url,
            "media_type": "image",
        }).execute()

    # Extract & link hashtags
    tags = extract_hashtags(caption, explicit_tags)
    for tag in tags:
        existing = sb.table("hashtags").select("id, usage_count").eq("tag", tag).limit(1).execute()
        if existing.data:
            hid = existing.data[0]["id"]
            sb.table("hashtags").update({"usage_count": existing.data[0]["usage_count"] + 1}).eq("id", hid).execute()
        else:
            h_res = sb.table("hashtags").insert({"tag": tag, "usage_count": 1}).execute()
            hid = h_res.data[0]["id"]
        sb.table("post_hashtags").insert({"post_id": post_id, "hashtag_id": hid}).execute()

    # Generate & store semantic embedding for Smart AI Search
    store_post_embedding(post_id, f"{title} {caption} {' '.join(tags)}")

    # Award Aura points server-side
    if mod_result["status"] == "approved":
        action = "thought_evolution" if parent_post_id else "create_thought"
        award_aura(g.user_id, action, reference_id=post_id)

    enriched = enrich_posts([new_post], g.user_id)[0]
    return jsonify({
        "thought": enriched,
        "moderation": mod_result,
        "sentiment": sentiment,
    }), 201


@post_bp.get("/posts/<post_id>")
@optional_auth
def get_post(post_id):
    pid = require_uuid(post_id, "post_id")
    sb = get_supabase_admin()
    res = sb.table("posts").select("*").eq("id", pid).limit(1).execute()
    if not res.data:
        raise AppError("Thought not found", 404, "NOT_FOUND")
    post = res.data[0]
    if post["moderation_status"] != "approved" and post["author_id"] != g.user_id:
        raise AppError("Thought is not accessible", 403, "FORBIDDEN")

    enriched = enrich_posts([post], g.user_id)[0]
    evolution = get_thought_evolution(pid, g.user_id)
    return jsonify({"thought": enriched, "evolution": evolution}), 200


@post_bp.put("/posts/<post_id>")
@require_auth
def update_post(post_id):
    pid = require_uuid(post_id, "post_id")
    sb = get_supabase_admin()
    existing = sb.table("posts").select("*").eq("id", pid).limit(1).execute()
    if not existing.data:
        raise AppError("Thought not found", 404, "NOT_FOUND")
    if existing.data[0]["author_id"] != g.user_id:
        raise AppError("You can only edit your own Thoughts", 403, "FORBIDDEN")

    data = request.get_json(silent=True) or {}
    updates = {}
    if "caption" in data:
        updates["caption"] = validate_non_empty_text(data["caption"], "caption", 3000)
    if "title" in data:
        updates["title"] = str(data["title"]).strip()[:160]
    if "emotion_tag" in data:
        updates["emotion_tag"] = validate_emotion_tag(data["emotion_tag"])

    if updates:
        combined = f"{updates.get('title', existing.data[0].get('title', ''))} {updates.get('caption', existing.data[0]['caption'])}"
        mod_res = moderate_content(combined, target_type="post", target_id=pid, user_id=g.user_id)
        if mod_res["status"] == "blocked":
            raise AppError(mod_res["reason"], 422, "CONTENT_BLOCKED")
        sentiment = analyze_sentiment(combined)
        updates["moderation_status"] = mod_res["status"]
        updates["sentiment_label"] = sentiment["label"]
        updates["sentiment_score"] = sentiment["score"]

        sb.table("posts").update(updates).eq("id", pid).execute()
        store_post_embedding(pid, combined)

    updated = sb.table("posts").select("*").eq("id", pid).limit(1).execute()
    return jsonify({"thought": enrich_posts(updated.data, g.user_id)[0]}), 200


@post_bp.delete("/posts/<post_id>")
@require_auth
def delete_post(post_id):
    pid = require_uuid(post_id, "post_id")
    sb = get_supabase_admin()
    existing = sb.table("posts").select("author_id").eq("id", pid).limit(1).execute()
    if not existing.data:
        raise AppError("Thought not found", 404, "NOT_FOUND")
    if existing.data[0]["author_id"] != g.user_id:
        raise AppError("You can only delete your own Thoughts", 403, "FORBIDDEN")

    sb.table("posts").delete().eq("id", pid).execute()
    return jsonify({"deleted": True, "post_id": pid}), 200


@post_bp.post("/posts/<post_id>/share")
@require_auth
def share_post(post_id):
    pid = require_uuid(post_id, "post_id")
    sb = get_supabase_admin()
    res = sb.table("posts").select("share_count").eq("id", pid).limit(1).execute()
    if not res.data:
        raise AppError("Thought not found", 404, "NOT_FOUND")
    new_count = (res.data[0].get("share_count") or 0) + 1
    sb.table("posts").update({"share_count": new_count}).eq("id", pid).execute()
    return jsonify({"share_count": new_count}), 200


@post_bp.post("/posts/upload-image")
@require_auth
def upload_post_image():
    if "file" not in request.files:
        raise AppError("No image file provided", 400, "MISSING_FILE")
    file = request.files["file"]
    ext = validate_image_filename(file.filename)
    file_bytes = file.read()
    if len(file_bytes) > 5 * 1024 * 1024:
        raise AppError("Image must be smaller than 5 MB", 413, "FILE_TOO_LARGE")

    storage_path = f"{g.user_id}/{uuid.uuid4()}.{ext}"
    sb = get_supabase_admin()
    try:
        sb.storage.from_("vibenet-media").upload(
            path=storage_path,
            file=file_bytes,
            file_options={"content-type": file.mimetype or f"image/{ext}"},
        )
        public_url = sb.storage.from_("vibenet-media").get_public_url(storage_path)
        return jsonify({"url": public_url, "path": storage_path}), 201
    except Exception as exc:
        raise AppError(f"Failed to upload image to Supabase Storage: {exc}", 502, "UPLOAD_FAILED")
