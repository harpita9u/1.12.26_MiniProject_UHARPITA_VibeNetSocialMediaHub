"""
VibeNet Social Media Hub - Wave 2 Demo Dataset Seeder
Safely adds 30 additional demo Viber profiles and 100 additional Thoughts
evenly distributed across Joy, Curiosity, Nostalgia, and Rage, plus sample
Echoes (reactions), Reverberations (comments), and Soul Links (follows).

Idempotent: re-running will reuse wave-2 accounts and skip duplicate posts/comments.
Preserves all existing real user data and wave-1 demo data.

Usage:
    cd d:\\VibeNet\\backend
    .\\venv\\Scripts\\python.exe -m scripts.seed_demo_wave2
"""

import argparse
import os
import random
import secrets
from datetime import datetime, timedelta, timezone

from app import create_app
from app.services.embedding_service import store_post_embedding
from app.services.gamification_service import compute_aura_tier
from app.services.sentiment_service import analyze_sentiment
from app.services.supabase_client import get_supabase_admin
from app.utils.validators import extract_hashtags

WAVE2_PROFILES = [
    ("arjun_cloud", "Arjun Verma", "Kubernetes & platform engineer automating multi-region clusters.", "Bengaluru, IN", ["kubernetes", "cloud", "devops", "python", "linux"]),
    ("claire_ai", "Claire Moreau", "AI safety researcher studying alignment & interpretable models.", "Lyon, FR", ["ai", "machine learning", "ethics", "research", "python"]),
    ("devon_mobile", "Devon Brooks", "React Native & Flutter builder shipping consumer apps.", "Chicago, US", ["mobile", "react", "ui design", "startups", "fitness"]),
    ("elisa_arch", "Elisa Conti", "Urban sketcher, architectural photographer, and espresso fan.", "Florence, IT", ["photography", "art", "architecture", "coffee", "travel"]),
    ("farid_data", "Farid Al-Sayed", "Analytics engineer modeling real-time streaming pipelines.", "Amman, JO", ["data science", "sql", "python", "databases", "books"]),
    ("grace_write", "Grace Holloway", "Technical writer & indie newsletter author.", "Edinburgh, UK", ["writing", "career", "web dev", "books", "tea"]),
    ("hiro_synth", "Hiroshi Sato", "Modular synth musician & WebAudio experiment creator.", "Osaka, JP", ["music", "synthwave", "audio", "javascript", "gaming"]),
    ("ines_product", "Ines Duarte", "Product manager turning user interviews into clean roadmaps.", "Lisbon, PT", ["product", "startups", "ui design", "travel", "surfing"]),
    ("jake_gamedev", "Jake Donovan", "Unity & shader programmer building cozy puzzle games.", "Austin, US", ["gamedev", "gaming", "pixel art", "c#", "music"]),
    ("kavya_nlp", "Kavya Reddy", "NLP engineer fine-tuning multilingual embedding models.", "Hyderabad, IN", ["nlp", "machine learning", "python", "ai", "research"]),
    ("lars_nordic", "Lars Andersen", "Backend Go & Python developer, winter cyclist.", "Copenhagen, DK", ["python", "cloud", "fitness", "cycling", "linux"]),
    ("mona_cinema", "Mona El-Gamal", "Film critic, colorist, and analog 35mm shooter.", "Alexandria, EG", ["movies", "photography", "art", "writing", "music"]),
    ("niko_sec", "Niko Papadopoulos", "Red-team engineer & open-source security educator.", "Athens, GR", ["cybersecurity", "linux", "networking", "python", "ctf"]),
    ("olivia_stem", "Olivia Bennett", "Physics grad student learning ML for climate modeling.", "Boston, US", ["machine learning", "climate", "python", "science", "running"]),
    ("pablo_taste", "Pablo Herrera", "Street food explorer, home chef, and travel vlogger.", "Bogota, CO", ["food", "travel", "cooking", "photography", "music"]),
    ("quinn_ux", "Quinn Harper", "Accessibility specialist & Tailwind CSS design advocate.", "Portland, US", ["ui design", "tailwind", "react", "web dev", "art"]),
    ("rhea_mentor", "Rhea Deshmukh", "Tech recruiter & mock-interview coach for new grads.", "Mumbai, IN", ["career", "interview prep", "college", "mentorship", "startups"]),
    ("soren_rust", "Soren Lindholm", "Systems & WebAssembly tinkerer obsessed with zero-cost abstractions.", "Gothenburg, SE", ["rust", "systems", "web dev", "linux", "chess"]),
    ("talia_zen", "Talia Cohen", "Pilates coach, breathwork guide, and marathoner.", "Tel Aviv, IL", ["fitness", "health", "running", "lifestyle", "cooking"]),
    ("uma_quant", "Uma Krishnan", "Algorithmic trading researcher & probability enthusiast.", "Singapore, SG", ["python", "math", "data science", "algorithms", "chess"]),
    ("vince_retro", "Vince Lombardi", "Retro console collector & pixel-art animator.", "Montreal, CA", ["gaming", "pixel art", "nostalgia", "movies", "art"]),
    ("wendy_bio", "Wendy Zhang", "Computational biologist & open-science contributor.", "Vancouver, CA", ["science", "python", "data science", "hiking", "photography"]),
    ("xavier_founder", "Xavier Laurent", "Second-time SaaS founder sharing transparent metrics.", "Paris, FR", ["startups", "entrepreneurship", "product", "ai", "career"]),
    ("yasmin_craft", "Yasmin Malik", "Ceramicist, botanical illustrator, and weekend hiker.", "Karachi, PK", ["art", "design", "nature", "photography", "tea"]),
    ("zane_ops", "Zane Carter", "SRE keeping high-traffic APIs fast and resilient.", "Denver, US", ["devops", "cloud", "linux", "hiking", "coffee"]),
    ("alina_ml", "Alina Novak", "Computer vision engineer working on medical imaging.", "Prague, CZ", ["machine learning", "ai", "python", "research", "health"]),
    ("ben_campus", "Ben Okafor", "Sophomore CS student building weekend AI side projects.", "Lagos, NG", ["college", "python", "ai", "hackathons", "react"]),
    ("camila_dance", "Camila Vargas", "Salsa dancer, UX researcher, and podcast host.", "Santiago, CL", ["ui design", "music", "fitness", "travel", "writing"]),
    ("darius_web", "Darius Vance", "Full-stack TypeScript & Flask builder.", "Atlanta, US", ["web dev", "react", "python", "flask", "gaming"]),
    ("esther_green", "Esther van Dijk", "Urban gardener, climate analyst, and cyclist.", "Utrecht, NL", ["climate", "nature", "data science", "cycling", "cooking"]),
]

# 20 distinct templates (5 per emotion: Joy, Curiosity, Nostalgia, Rage) -> 100 Thoughts = 25 each!
WAVE2_THOUGHTS = [
    # JOY (5)
    ("First production deploy with zero downtime", "Rolled out our Flask + Supabase update smoothly today and watched live metrics stay green! #devops #python #webdev", "Joy"),
    ("Won best AI track at campus hackathon", "Our team built a semantic study buddy in 36 hours and demoed it live without a hitch. So grateful! #hackathons #ai #college", "Joy"),
    ("Morning 10K personal best!", "Shaved 90 seconds off my pace along the river trail at sunrise. Movement is pure fuel. #fitness #running #health", "Joy"),
    ("Published my first open-source React hook", "Already got 15 stars and two helpful PRs from fellow builders across the globe. #react #opensource #webdev", "Joy"),
    ("Homemade wood-fired pizza night", "48-hour fermented dough with charred basil and fresh mozzarella — crispy perfection! #food #cooking #lifestyle", "Joy"),
    # CURIOSITY (5)
    ("How do you evaluate vector search relevance?", "Experimenting with cosine similarity thresholds in pgvector — curious what chunking strategies work best for short posts. #machinelearning #pgvector #ai", "Curiosity"),
    ("What makes a community Tribe thrive long-term?", "Is it weekly prompts, small member counts, or active moderators? Would love to hear your observations. #community #startups #product", "Curiosity"),
    ("Exploring Rust + WebAssembly for audio DSP", "Can browser-based modular synths match native latency using AudioWorklets and WASM? Testing this weekend! #rust #music #webdev", "Curiosity"),
    ("Why do some technical blogs stick in memory?", "Is it clear diagrams, honest debugging stories, or concise code snippets? Drop your favorite example. #writing #career #learning", "Curiosity"),
    ("Comparing Gemini and Groq latency on structured JSON", "Measuring time-to-first-token across different prompt sizes for real-time smart replies. #ai #gemini #groq", "Curiosity"),
    # NOSTALGIA (5)
    ("Remembering my first HTML page in Notepad", "Marquee tags, neon backgrounds, and pure excitement seeing localhost render in a browser. #webdev #nostalgia #coding", "Nostalgia"),
    ("Dusting off my 2008 film camera", "Found an old roll of 35mm street photos from college — grain and imperfections have so much soul. #photography #art #movies", "Nostalgia"),
    ("Late-night co-op gaming on CRT TVs", "Split-screen racing with friends and zero microtransactions — simpler, louder weekends. #gaming #nostalgia #pixelart", "Nostalgia"),
    ("Old-school iPod shuffle playlists", "Listening to an entire album front-to-back without skipping tracks hits completely differently. #music #synthwave #lifestyle", "Nostalgia"),
    ("First internship notebook rediscovered", "Flipped through my handwritten notes from day one as a junior dev. Wild how far we grow in a few years. #career #college #mentorship", "Nostalgia"),
    # RAGE (5)
    ("Stop shipping breaking API changes without versioning", "Nothing ruins a Monday faster than an undocumented payload change silently breaking production clients. #webdev #flask #devops", "Rage"),
    ("Interview loops with 7 rounds for entry-level roles", "Asking new grads to build a full SaaS app for free as a take-home is exhausting and unfair. #career #interviewprep #college", "Rage"),
    ("Dark patterns on cookie banners", "Making 'Accept All' one bright click and hiding 'Reject' behind 4 toggles needs to end. #uidesign #ethics #webdev", "Rage"),
    ("Silent failures in async background jobs", "If a worker crashes without structured error logging, debugging becomes pure guesswork. #python #cloud #devops", "Rage"),
    ("Clickbait AI demos that fake real metrics", "Fake benchmarks hurt everyone trying to build honest, verifiable ML products. #ai #machinelearning #startups", "Rage"),
]

WAVE2_COMMENTS = [
    "Completely relate to this — thanks for sharing it openly!",
    "Great breakdown. Saving this for my next sprint.",
    "Haha, this brought back so many memories!",
    "100% agree. Honest engineering over hype every single time.",
    "Have you tried benchmarking this on smaller batches too?",
    "Congrats!! Well-deserved milestone.",
]

REACTION_TYPES = ["like", "love", "fire", "mindblown", "support"]


def _resolve_password(cli_password: str | None) -> str:
    if cli_password:
        return cli_password
    return os.getenv("DEMO_USER_PASSWORD") or f"VibeW2#{secrets.token_hex(6)}!"


def seed_wave2(demo_password: str, with_embeddings: bool = True) -> dict:
    app = create_app()
    rng = random.Random(2026)

    with app.app_context():
        sb = get_supabase_admin()
        stats = {
            "wave2_users_created": 0,
            "wave2_users_reused": 0,
            "wave2_interests_added": 0,
            "wave2_posts_created": 0,
            "wave2_emotions": {"Joy": 0, "Curiosity": 0, "Nostalgia": 0, "Rage": 0},
            "wave2_reactions": 0,
            "wave2_comments": 0,
            "wave2_follows": 0,
        }

        existing_profiles = sb.table("profiles").select("id, username").execute().data or []
        existing_by_uname = {r["username"]: r["id"] for r in existing_profiles}

        wave2_uids = []
        for uname, display_name, bio, location, interests in WAVE2_PROFILES:
            email = f"demo2.{uname}@vibenet.demo"
            uid = existing_by_uname.get(uname)
            if uid:
                stats["wave2_users_reused"] += 1
            else:
                try:
                    created = sb.auth.admin.create_user({
                        "email": email,
                        "password": demo_password,
                        "email_confirm": True,
                        "user_metadata": {"username": uname, "display_name": display_name, "is_demo": True, "wave": 2},
                    })
                    uid = created.user.id
                    stats["wave2_users_created"] += 1
                except Exception:
                    all_users = sb.auth.admin.list_users()
                    matched = next((u for u in all_users if u.email == email), None)
                    if not matched:
                        continue
                    uid = matched.id
                    stats["wave2_users_reused"] += 1

            aura_pts = rng.choice([30, 75, 130, 210, 320, 460, 620, 840, 1100, 1450])
            aura_lvl, aura_col, _ = compute_aura_tier(aura_pts)
            sb.table("profiles").upsert({
                "id": uid,
                "username": uname,
                "display_name": display_name,
                "bio": bio,
                "location": location,
                "avatar_url": f"https://api.dicebear.com/9.x/avataaars/svg?seed={uname}",
                "aura_points": aura_pts,
                "aura_level": aura_lvl,
                "aura_color": aura_col,
            }).execute()

            for intr in interests:
                try:
                    sb.table("user_interests").insert({"user_id": uid, "interest": intr}).execute()
                    stats["wave2_interests_added"] += 1
                except Exception:
                    pass

            wave2_uids.append(uid)

        # Fetch existing tribes to link ~70% of wave-2 posts to real tribes
        tribes = sb.table("tribes").select("id").eq("is_private", False).execute().data or []
        tribe_ids = [t["id"] for t in tribes]

        # Idempotent post check for wave-2 users
        existing_w2_posts = (
            sb.table("posts")
            .select("id, emotion_tag")
            .in_("author_id", wave2_uids)
            .execute()
            .data or []
        )
        w2_post_ids = [p["id"] for p in existing_w2_posts]

        if len(w2_post_ids) < 100:
            needed = 100 - len(w2_post_ids)
            now = datetime.now(timezone.utc)
            for i in range(needed):
                tpl_title, tpl_cap, tpl_emo = WAVE2_THOUGHTS[i % len(WAVE2_THOUGHTS)]
                round_num = i // len(WAVE2_THOUGHTS) + 1
                title = f"{tpl_title} (#{round_num})" if round_num > 1 else tpl_title
                author_id = wave2_uids[(i * 3 + rng.randint(0, 4)) % len(wave2_uids)]
                tribe_id = rng.choice(tribe_ids) if (tribe_ids and rng.random() < 0.7) else None

                hours_ago = rng.uniform(0.5, 22.0) if i < 30 else rng.uniform(24.0, 336.0)
                created_at = (now - timedelta(hours=hours_ago)).isoformat()

                sent = analyze_sentiment(f"{title} {tpl_cap}")
                p_res = sb.table("posts").insert({
                    "author_id": author_id,
                    "tribe_id": tribe_id,
                    "title": title,
                    "caption": tpl_cap,
                    "emotion_tag": tpl_emo,
                    "sentiment_label": sent["label"],
                    "sentiment_score": sent["score"],
                    "moderation_status": "approved",
                    "share_count": rng.randint(0, 6),
                    "created_at": created_at,
                }).execute()
                pid = p_res.data[0]["id"]
                w2_post_ids.append(pid)
                stats["wave2_posts_created"] += 1
                stats["wave2_emotions"][tpl_emo] += 1

                if i % 4 == 0:
                    sb.table("post_media").insert({
                        "post_id": pid,
                        "media_url": f"https://picsum.photos/seed/vibenetw2_{i}/800/450",
                        "media_type": "image",
                    }).execute()

                for tag in extract_hashtags(tpl_cap):
                    ex_tag = sb.table("hashtags").select("id, usage_count").eq("tag", tag).limit(1).execute()
                    if ex_tag.data:
                        hid = ex_tag.data[0]["id"]
                        sb.table("hashtags").update({"usage_count": ex_tag.data[0]["usage_count"] + 1}).eq("id", hid).execute()
                    else:
                        hid = sb.table("hashtags").insert({"tag": tag, "usage_count": 1}).execute().data[0]["id"]
                    try:
                        sb.table("post_hashtags").insert({"post_id": pid, "hashtag_id": hid}).execute()
                    except Exception:
                        pass

                if with_embeddings:
                    store_post_embedding(pid, f"{title} {tpl_cap}")

        # Sample Echoes (reactions) on wave-2 posts
        existing_w2_reacts = len(
            sb.table("reactions").select("id").in_("user_id", wave2_uids).execute().data or []
        )
        if existing_w2_reacts < 150:
            for _ in range(170 - existing_w2_reacts):
                try:
                    sb.table("reactions").insert({
                        "post_id": rng.choice(w2_post_ids),
                        "user_id": rng.choice(wave2_uids),
                        "reaction_type": rng.choice(REACTION_TYPES),
                    }).execute()
                    stats["wave2_reactions"] += 1
                except Exception:
                    pass

        # Sample Reverberations (comments) on wave-2 posts
        existing_w2_comments = len(
            sb.table("comments").select("id").in_("author_id", wave2_uids).execute().data or []
        )
        if existing_w2_comments < 60:
            for _ in range(60 - existing_w2_comments):
                c_text = rng.choice(WAVE2_COMMENTS)
                sent = analyze_sentiment(c_text)
                sb.table("comments").insert({
                    "post_id": rng.choice(w2_post_ids),
                    "author_id": rng.choice(wave2_uids),
                    "content": c_text,
                    "sentiment_label": sent["label"],
                    "sentiment_score": sent["score"],
                    "moderation_status": "approved",
                }).execute()
                stats["wave2_comments"] += 1

        # Sample Soul Links (follows) among wave-2 users
        existing_w2_follows = len(
            sb.table("follows").select("id").in_("follower_id", wave2_uids).execute().data or []
        )
        if existing_w2_follows < 40:
            for _ in range(55 - existing_w2_follows):
                u1, u2 = rng.sample(wave2_uids, 2)
                try:
                    sb.table("follows").insert({"follower_id": u1, "following_id": u2}).execute()
                    stats["wave2_follows"] += 1
                except Exception:
                    pass

        return stats


def main():
    parser = argparse.ArgumentParser(description="Seed Wave 2 VibeNet demo dataset (+30 Vibers, +100 Thoughts).")
    parser.add_argument("--password", help="Password for wave-2 demo accounts.")
    parser.add_argument("--skip-embeddings", action="store_true", help="Skip generating embeddings.")
    args = parser.parse_args()

    stats = seed_wave2(_resolve_password(args.password), with_embeddings=not args.skip_embeddings)
    print("WAVE2_SEED_COMPLETE:", stats)


if __name__ == "__main__":
    main()
