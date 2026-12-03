"""
VibeNet Social Media Hub - Repeatable Demo Dataset Seeder
Populates 30 demo Vibers, 10 Tribes, 40+ memberships, 100 Thoughts,
200+ Echoes, 100 Reverberations, 60+ Soul Links, 50 Notifications,
15 DM conversations (60 messages), hashtags, media, and embeddings.

Usage:
    cd d:\\VibeNet\\backend
    .\\venv\\Scripts\\python.exe -m scripts.seed_demo_data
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

DEMO_PROFILES = [
    ("aarav_ai", "Aarav Mehta", "ML Researcher & grad student exploring transformers & edge AI.", "Bengaluru, IN", ["machine learning", "python", "ai", "deep learning", "research"]),
    ("maya_ux", "Maya Lin", "Product designer crafting futuristic interfaces & design systems.", "San Francisco, US", ["ui design", "figma", "web dev", "photography", "art"]),
    ("liam_dev", "Liam O'Connor", "Full-stack engineer building with React, Flask, and PostgreSQL.", "Dublin, IE", ["react", "python", "flask", "web dev", "startups"]),
    ("zara_lens", "Zara Al-Mansoor", "Street photographer & visual storyteller chasing golden hour.", "Dubai, AE", ["photography", "travel", "art", "cinema", "coffee"]),
    ("kenji_play", "Kenji Takahashi", "Indie game dev, shader tinkerer, and retro RPG enthusiast.", "Tokyo, JP", ["gaming", "gamedev", "pixel art", "music", "japanese"]),
    ("sofia_fit", "Sofia Morales", "Marathon runner, nutrition nerd, and morning mobility advocate.", "Madrid, ES", ["fitness", "running", "health", "cooking", "travel"]),
    ("noah_cloud", "Noah Jenkins", "DevOps & distributed systems engineer. Automating all the things.", "Austin, US", ["cloud", "devops", "linux", "python", "startups"]),
    ("priya_data", "Priya Nair", "Data scientist turning messy datasets into clear stories.", "Hyderabad, IN", ["data science", "machine learning", "python", "sql", "books"]),
    ("elena_sound", "Elena Petrova", "Synthwave producer, vinyl collector, and late-night coder.", "Berlin, DE", ["music", "synthwave", "audio", "web dev", "movies"]),
    ("marcus_founder", "Marcus Vance", "Bootstrapping AI developer tools. Always learning from builders.", "New York, US", ["startups", "ai", "product", "career", "entrepreneurship"]),
    ("chloe_campus", "Chloe Tremblay", "CS senior documenting hackathons, internships, and exam survival.", "Montreal, CA", ["college", "python", "interview prep", "hackathons", "react"]),
    ("rohan_sec", "Rohan Kulkarni", "AppSec analyst & CTF player. Making the web safer one PR at a time.", "Pune, IN", ["cybersecurity", "linux", "python", "networking", "gaming"]),
    ("hana_bake", "Hana Kim", "Foodie, sourdough baker, and weekend café explorer.", "Seoul, KR", ["food", "travel", "photography", "cooking", "lifestyle"]),
    ("ethan_film", "Ethan Brooks", "Cinematography student & sci-fi movie essayist.", "London, UK", ["movies", "photography", "art", "writing", "music"]),
    ("ananya_ml", "Ananya Sharma", "Building my first RAG & NLP projects while prepping for ML roles.", "Delhi, IN", ["machine learning", "nlp", "python", "interview prep", "ai"]),
    ("lucas_react", "Lucas Silva", "Frontend architect obsessed with Tailwind CSS and micro-interactions.", "São Paulo, BR", ["react", "tailwind", "web dev", "ui design", "javascript"]),
    ("nadia_bio", "Nadia Hassan", "Bioinformatics researcher bridging genomics and Python.", "Cairo, EG", ["python", "data science", "science", "ai", "research"]),
    ("owen_trail", "Owen Gallagher", "Trail runner, minimalist camper, and landscape photographer.", "Vancouver, CA", ["fitness", "travel", "photography", "hiking", "nature"]),
    ("tara_craft", "Tara Kapoor", "Digital illustrator & Procreate brush maker.", "Mumbai, IN", ["art", "design", "photography", "movies", "coffee"]),
    ("diego_algo", "Diego Mendoza", "Competitive programmer & algorithms tutor.", "Mexico City, MX", ["algorithms", "interview prep", "python", "c++", "college"]),
    ("freya_green", "Freya Lindqvist", "Climate tech analyst & sustainable living advocate.", "Stockholm, SE", ["startups", "climate", "data science", "travel", "fitness"]),
    ("sam_pod", "Samir Patel", "Tech podcaster interviewing indie hackers and AI researchers.", "Toronto, CA", ["startups", "ai", "career", "music", "writing"]),
    ("yuna_ui", "Yuna Park", "Motion designer & creative technologist.", "Busan, KR", ["ui design", "art", "react", "gaming", "music"]),
    ("caleb_rust", "Caleb Wright", "Systems programmer exploring Rust, WebAssembly, and game engines.", "Seattle, US", ["rust", "gamedev", "systems", "linux", "gaming"]),
    ("meera_career", "Meera Iyer", "Engineering mentor helping students land their first tech role.", "Chennai, IN", ["career", "interview prep", "college", "python", "mentorship"]),
    ("leo_espresso", "Leo Rossi", "Home barista, Italian food lover, and mobile app developer.", "Milan, IT", ["food", "coffee", "web dev", "travel", "photography"]),
    ("nina_quant", "Nina Kowalski", "Quantitative analyst & probability puzzle fan.", "Warsaw, PL", ["python", "math", "data science", "chess", "books"]),
    ("omar_vr", "Omar Farooq", "XR developer building spatial computing prototypes.", "Lahore, PK", ["gaming", "ai", "3d", "react", "startups"]),
    ("iris_zen", "Iris Chen", "Yoga instructor, mindfulness writer, and amateur astronomer.", "Taipei, TW", ["fitness", "health", "writing", "photography", "nature"]),
    ("victor_ops", "Victor Hugo", "Backend engineer scaling APIs and mentoring junior devs.", "Paris, FR", ["python", "flask", "databases", "career", "movies"]),
]

DEMO_TRIBES = [
    ("AI & Machine Learning Hub", "Discuss transformers, RAG, NLP, and hands-on ML projects.", "AI & ML"),
    ("Full-Stack Web Builders", "React, Tailwind, Flask, and modern web architecture.", "Web Dev"),
    ("Design & Visual Craft", "UI/UX, typography, motion design, and creative critique.", "Design"),
    ("Campus & Interview Prep", "Hackathons, DSA, internships, and college survival tips.", "Career"),
    ("Indie Game Forge", "Game engines, shaders, pixel art, and playtesting.", "Gaming"),
    ("Shutter & Frame", "Street photography, editing workflows, and visual storytelling.", "Design"),
    ("Startup & Indie Founders", "Shipping MVPs, user feedback, and bootstrapping lessons.", "Career"),
    ("Sonic Frequencies", "Synthwave, vinyl finds, and coding playlists.", "Music"),
    ("Peak Motion & Wellness", "Running, strength training, nutrition, and mindful habits.", "Fitness"),
    ("Wanderlust & Kitchen", "Travel stories, hidden cafés, and homemade recipes.", "General"),
]

THOUGHT_TEMPLATES = [
    ("Built my first semantic search pipeline", "Just connected SentenceTransformers with pgvector today! Watching natural-language queries surface relevant notes feels like magic. #machinelearning #python #ai", "Joy", "AI & Machine Learning Hub"),
    ("Why clean API error handling matters", "Spent 2 hours debugging a silent 500 before realizing we needed structured JSON error codes. Always surface actionable context! #python #flask #webdev", "Curiosity", "Full-Stack Web Builders"),
    ("Late-night hackathon energy", "3 AM coffee, 4 teammates, and our prototype finally deployed without a single console error. College hackathons hit different. #college #hackathons #react", "Joy", "Campus & Interview Prep"),
    ("Dark mode contrast checklist", "Subtle navy surfaces with crisp indigo accents beat pure #000000 every time for readability. What is your go-to palette? #uidesign #tailwind #webdev", "Curiosity", "Design & Visual Craft"),
    ("Golden hour on the metro", "Caught this reflection right after the rain cleared. Sometimes the best shots happen on your commute home. #photography #art #travel", "Nostalgia", "Shutter & Frame"),
    ("Shader experiments in Godot", "Finally got my cel-shading outline pass working at 120 FPS. Indie gamedev is pure problem-solving joy. #gaming #gamedev #pixelart", "Joy", "Indie Game Forge"),
    ("Shipped our MVP to 10 beta users", "Half of them broke onboarding in 30 seconds, and that feedback is worth its weight in gold. #startups #product #entrepreneurship", "Curiosity", "Startup & Indie Founders"),
    ("5K morning run before standup", "Starting the day with 25 minutes outdoors completely resets my focus for deep coding blocks. #fitness #running #health", "Joy", "Peak Motion & Wellness"),
    ("Homemade ramen broth from scratch", "Simmered for 6 hours with roasted garlic and miso. Worth every minute of patience. #food #cooking #lifestyle", "Joy", "Wanderlust & Kitchen"),
    ("Mock interviews changed my confidence", "Practicing explaining my thought process out loud mattered way more than memorizing 200 LeetCode problems. #interviewprep #career #college", "Curiosity", "Campus & Interview Prep"),
    ("Synthwave albums for deep work", "Drop your favorite instrumental electronic album for late-night debugging sessions! #music #synthwave #coding", "Nostalgia", "Sonic Frequencies"),
    ("Why I switched from REST guesswork to schemas", "Explicit validation on every payload saved us from three subtle data corruption bugs this week. #python #databases #webdev", "Curiosity", "Full-Stack Web Builders"),
    ("Unpopular opinion on AI wrappers", "A great workflow around an LLM that solves a real pain point is still real engineering. #ai #startups #product", "Rage", "Startup & Indie Founders"),
    ("Missing old-school LAN parties", "Nothing beats carrying a heavy monitor to a friend's living room for 12 hours of co-op. #gaming #nostalgia #movies", "Nostalgia", "Indie Game Forge"),
    ("Evaluating LLM outputs honestly", "Never trust vibes alone — build a small 30-case eval set before tweaking prompts. #machinelearning #ai #nlp", "Curiosity", "AI & Machine Learning Hub"),
    ("Weekend mountain trail reset", "Zero cell signal, crisp pine air, and 14km of switchbacks. Back at the keyboard recharged. #travel #hiking #photography", "Joy", "Peak Motion & Wellness"),
    ("First open-source PR merged!", "It was just a documentation fix and a unit test, but seeing that purple merge badge felt incredible. #career #python #react", "Joy", "Campus & Interview Prep"),
    ("Why micro-interactions matter", "A 150ms hover transition and clear loading state make an app feel 10x more responsive. #uidesign #react #tailwind", "Curiosity", "Design & Visual Craft"),
    ("Espresso dial-in breakthrough", "18g in, 36g out in 28 seconds — sweetest shot of the month. #coffee #food #lifestyle", "Joy", "Wanderlust & Kitchen"),
    ("Debugging race conditions on Fridays", "Whoever schedules a production deploy at 4:55 PM on Friday deserves only decaf coffee. #devops #webdev #cloud", "Rage", "Full-Stack Web Builders"),
]

COMMENT_SAMPLES = [
    "Love this perspective! Totally aligns with what I observed this week.",
    "Bookmarking this for my weekend project — thanks for sharing!",
    "Could not agree more. Clean fundamentals always win.",
    "Haha, been there! That debugging moment is so relatable.",
    "Congrats on the milestone! Keep building and sharing.",
    "Interesting take — have you tried benchmarking the alternative?",
    "The lighting and composition here are unreal!",
    "Adding this to my study playlist right now.",
]

DM_SAMPLES = [
    "Hey! Loved your recent Thought on AI workflows.",
    "Thanks! Are you building anything with Gemini or Groq right now?",
    "Yes! Working on a semantic search side project this weekend.",
    "Let's swap notes once you push the repo!",
    "Are you joining the Campus & Interview Prep Tribe session?",
    "Definitely, I'll be there around 7 PM.",
    "Great shot from your weekend hike — what lens did you use?",
    "Just a compact 35mm prime! Super light for trails.",
]

REACTION_TYPES = ["like", "love", "fire", "mindblown", "support"]


def _resolve_demo_password(cli_password: str | None) -> str:
    if cli_password:
        return cli_password
    env_pw = os.getenv("DEMO_USER_PASSWORD")
    if env_pw:
        return env_pw
    return f"VibeDemo#{secrets.token_hex(6)}!"


def seed_all(demo_password: str, with_embeddings: bool = True):
    app = create_app()
    rng = random.Random(42)

    with app.app_context():
        sb = get_supabase_admin()
        stats = {
            "users_created": 0,
            "users_reused": 0,
            "profiles_updated": 0,
            "interests_added": 0,
            "tribes_created": 0,
            "tribe_members": 0,
            "posts_created": 0,
            "post_media": 0,
            "reactions": 0,
            "comments": 0,
            "follows": 0,
            "notifications": 0,
            "dm_conversations": 0,
            "direct_messages": 0,
            "badges_awarded": 0,
        }

        # 1. Create or reuse 30 Demo Vibers via Supabase Auth Admin API
        existing_profiles_res = sb.table("profiles").select("id, username").execute()
        existing_by_uname = {r["username"]: r["id"] for r in (existing_profiles_res.data or [])}

        demo_user_ids = []
        demo_user_map = {}

        for idx, (uname, display_name, bio, location, interests) in enumerate(DEMO_PROFILES):
            email = f"demo.{uname}@vibenet.demo"
            uid = existing_by_uname.get(uname)
            if uid:
                stats["users_reused"] += 1
            else:
                try:
                    created = sb.auth.admin.create_user({
                        "email": email,
                        "password": demo_password,
                        "email_confirm": True,
                        "user_metadata": {
                            "username": uname,
                            "display_name": display_name,
                            "is_demo": True,
                        },
                    })
                    uid = created.user.id
                    stats["users_created"] += 1
                except Exception:
                    # Fallback lookup if auth user existed without matching username
                    all_users = sb.auth.admin.list_users()
                    matched = next((u for u in all_users if u.email == email), None)
                    if not matched:
                        continue
                    uid = matched.id
                    stats["users_reused"] += 1

            aura_pts = rng.choice([25, 65, 120, 190, 280, 410, 560, 780, 950, 1320])
            aura_lvl, aura_col, _ = compute_aura_tier(aura_pts)
            avatar_url = f"https://api.dicebear.com/9.x/avataaars/svg?seed={uname}"

            sb.table("profiles").upsert({
                "id": uid,
                "username": uname,
                "display_name": display_name,
                "bio": bio,
                "location": location,
                "avatar_url": avatar_url,
                "aura_points": aura_pts,
                "aura_level": aura_lvl,
                "aura_color": aura_col,
            }).execute()
            stats["profiles_updated"] += 1

            for intr in interests:
                try:
                    sb.table("user_interests").insert({"user_id": uid, "interest": intr}).execute()
                    stats["interests_added"] += 1
                except Exception:
                    pass

            demo_user_ids.append(uid)
            demo_user_map[uid] = {"username": uname, "display_name": display_name, "aura_points": aura_pts}

        if len(demo_user_ids) < 10:
            raise RuntimeError("Fewer than 10 demo users were provisioned; aborting seed.")

        # 2. Create 10 Tribes & 45+ memberships
        tribe_map = {}
        existing_tribes = {t["name"]: t["id"] for t in (sb.table("tribes").select("id, name").execute().data or [])}

        for idx, (t_name, t_desc, t_cat) in enumerate(DEMO_TRIBES):
            if t_name in existing_tribes:
                tid = existing_tribes[t_name]
            else:
                slug = t_name.lower().replace("&", "and").replace(" ", "-")
                slug = "".join(ch for ch in slug if ch.isalnum() or ch == "-")
                owner_id = demo_user_ids[idx % len(demo_user_ids)]
                res = sb.table("tribes").insert({
                    "name": t_name,
                    "slug": slug,
                    "description": t_desc,
                    "category": t_cat,
                    "created_by": owner_id,
                    "member_count": 0,
                }).execute()
                tid = res.data[0]["id"]
                stats["tribes_created"] += 1
            tribe_map[t_name] = tid

            # Add 5-7 members per tribe
            members = rng.sample(demo_user_ids, k=rng.randint(5, 7))
            for m_idx, m_uid in enumerate(members):
                try:
                    sb.table("tribe_members").insert({
                        "tribe_id": tid,
                        "user_id": m_uid,
                        "role": "owner" if m_idx == 0 else "member",
                    }).execute()
                    stats["tribe_members"] += 1
                except Exception:
                    pass

            mc = sb.table("tribe_members").select("id", count="exact").eq("tribe_id", tid).execute().count or 0
            sb.table("tribes").update({"member_count": mc}).eq("id", tid).execute()

        # 3. Check existing demo posts so re-runs stay idempotent
        existing_demo_posts = (
            sb.table("posts")
            .select("id, author_id, title")
            .in_("author_id", demo_user_ids)
            .execute()
            .data or []
        )
        post_ids = [p["id"] for p in existing_demo_posts]

        if len(post_ids) < 100:
            needed = 100 - len(post_ids)
            now = datetime.now(timezone.utc)
            created_posts = []
            for i in range(needed):
                tpl_title, tpl_cap, tpl_emo, tpl_tribe = THOUGHT_TEMPLATES[i % len(THOUGHT_TEMPLATES)]
                suffix = f" (Part {i // len(THOUGHT_TEMPLATES) + 1})" if i >= len(THOUGHT_TEMPLATES) else ""
                title = f"{tpl_title}{suffix}"
                caption = tpl_cap
                author_id = demo_user_ids[(i * 7 + rng.randint(0, 5)) % len(demo_user_ids)]
                tribe_id = tribe_map.get(tpl_tribe) if rng.random() < 0.75 else None
                parent_id = created_posts[i - 5]["id"] if (i >= 10 and i % 15 == 0) else None

                # Spread 30% of posts within last 24h for Trending Realms, rest over 14 days
                hours_ago = rng.uniform(0.5, 22.0) if i < 30 else rng.uniform(24.0, 336.0)
                created_at = (now - timedelta(hours=hours_ago)).isoformat()

                sent = analyze_sentiment(f"{title} {caption}")
                p_res = sb.table("posts").insert({
                    "author_id": author_id,
                    "tribe_id": tribe_id,
                    "parent_post_id": parent_id,
                    "title": title,
                    "caption": caption,
                    "emotion_tag": tpl_emo,
                    "sentiment_label": sent["label"],
                    "sentiment_score": sent["score"],
                    "moderation_status": "approved",
                    "share_count": rng.randint(0, 8),
                    "created_at": created_at,
                }).execute()
                new_p = p_res.data[0]
                pid = new_p["id"]
                created_posts.append(new_p)
                post_ids.append(pid)
                stats["posts_created"] += 1

                # Safe placeholder image on ~35% of posts
                if i % 3 == 0:
                    sb.table("post_media").insert({
                        "post_id": pid,
                        "media_url": f"https://picsum.photos/seed/vibenet{i}/800/450",
                        "media_type": "image",
                    }).execute()
                    stats["post_media"] += 1

                # Hashtags
                for tag in extract_hashtags(caption):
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
                    store_post_embedding(pid, f"{title} {caption}")

        # 4. 220 Echoes (reactions)
        for _ in range(240):
            pid = rng.choice(post_ids)
            uid = rng.choice(demo_user_ids)
            rtype = rng.choice(REACTION_TYPES)
            try:
                sb.table("reactions").insert({
                    "post_id": pid,
                    "user_id": uid,
                    "reaction_type": rtype,
                }).execute()
                stats["reactions"] += 1
            except Exception:
                pass

        # 5. 100 Reverberations (comments)
        existing_comments_count = len(
            sb.table("comments").select("id").in_("author_id", demo_user_ids).execute().data or []
        )
        if existing_comments_count < 100:
            for i in range(100 - existing_comments_count):
                pid = rng.choice(post_ids)
                uid = rng.choice(demo_user_ids)
                content = rng.choice(COMMENT_SAMPLES)
                sent = analyze_sentiment(content)
                sb.table("comments").insert({
                    "post_id": pid,
                    "author_id": uid,
                    "content": content,
                    "sentiment_label": sent["label"],
                    "sentiment_score": sent["score"],
                    "moderation_status": "approved",
                }).execute()
                stats["comments"] += 1

        # 6. 70 Soul Links (follows)
        for _ in range(90):
            u1, u2 = rng.sample(demo_user_ids, 2)
            try:
                sb.table("follows").insert({"follower_id": u1, "following_id": u2}).execute()
                stats["follows"] += 1
            except Exception:
                pass

        # 7. 50 Notifications
        existing_notifs = len(
            sb.table("notifications").select("id").in_("user_id", demo_user_ids).execute().data or []
        )
        if existing_notifs < 50:
            for i in range(50 - existing_notifs):
                recipient, actor = rng.sample(demo_user_ids, 2)
                ntype = rng.choice(["echo", "reverberation", "soul_link"])
                msg = {
                    "echo": "Sent a fire Echo to your Thought",
                    "reverberation": "Left a Reverberation on your Thought",
                    "soul_link": "Formed a new Soul Link with you",
                }[ntype]
                sb.table("notifications").insert({
                    "user_id": recipient,
                    "actor_id": actor,
                    "type": ntype,
                    "message": msg,
                    "is_read": i % 3 == 0,
                }).execute()
                stats["notifications"] += 1

        # 8. 15 Direct-Message Conversations & 60 Messages
        existing_dms = len(
            sb.table("direct_messages").select("id").in_("sender_id", demo_user_ids).execute().data or []
        )
        if existing_dms < 60:
            pairs = []
            for idx in range(15):
                u1 = demo_user_ids[idx]
                u2 = demo_user_ids[(idx + 1) % len(demo_user_ids)]
                pairs.append((u1, u2))
            stats["dm_conversations"] = len(pairs)

            for p_idx, (u1, u2) in enumerate(pairs):
                for m_idx in range(4):
                    sender = u1 if m_idx % 2 == 0 else u2
                    receiver = u2 if sender == u1 else u1
                    text = DM_SAMPLES[(p_idx * 4 + m_idx) % len(DM_SAMPLES)]
                    sb.table("direct_messages").insert({
                        "sender_id": sender,
                        "receiver_id": receiver,
                        "content": text,
                        "is_read": m_idx < 2,
                    }).execute()
                    stats["direct_messages"] += 1

        # 9. Badges for eligible demo Vibers
        badges = sb.table("badges").select("id, slug, threshold_points").execute().data or []
        for uid in demo_user_ids:
            pts = demo_user_map[uid]["aura_points"]
            for b in badges:
                if pts >= b.get("threshold_points", 0):
                    try:
                        sb.table("user_badges").insert({"user_id": uid, "badge_id": b["id"]}).execute()
                        stats["badges_awarded"] += 1
                    except Exception:
                        pass

        return stats


def main():
    parser = argparse.ArgumentParser(description="Seed realistic VibeNet demo dataset.")
    parser.add_argument("--password", help="Password for demo accounts (or set DEMO_USER_PASSWORD env var).")
    parser.add_argument("--skip-embeddings", action="store_true", help="Skip generating SentenceTransformer embeddings.")
    args = parser.parse_args()

    pw = _resolve_demo_password(args.password)
    stats = seed_all(demo_password=pw, with_embeddings=not args.skip_embeddings)
    print("SEED_COMPLETE:", stats)


if __name__ == "__main__":
    main()
