# VibeNet Social Media Hub
**WHERE EVERY VIBE FINDS ITS TRIBE**

VibeNet is an AI-powered full-stack social networking platform built with **React + Vite + Tailwind CSS**, **Python Flask**, **Supabase (PostgreSQL + Auth + Storage + RLS + pgvector)**, and dual LLM providers (**Google Gemini** & **Groq**).

---

## VibeNet Universe Terminology

| Term | Meaning |
|---|---|
| **Vibers** | Registered users |
| **Thoughts** | Posts (with optional images, hashtags, and emotion tags: Joy, Curiosity, Nostalgia, Rage) |
| **Echoes** | Reactions (`like`, `love`, `fire`, `mindblown`, `support`) |
| **Reverberations** | Comments & nested replies |
| **Soul Links** | Friendships / follower connections & direct messages |
| **Tribes** | Interest-based communities |
| **Trending Realms** | 24-hour engagement-weighted trending content |
| **Aura & Aura Colors** | Server-side progression points, levels, and visual ring colors |
| **Badges** | Unlockable achievements |
| **Thought Evolution** | Derivative and follow-up Thoughts linked to an original Thought |

---

## Seven Integrated AI Features + Vibe AI

1. **AI Post Generator** (`/api/ai/generate-post`, `/api/ai/suggest-hashtags`): Drafts Thoughts from short ideas, adjusts tone, suggests titles/hashtags, and lets Vibers edit before publishing.
2. **Personalized AI Feed** (`/api/feed`): Transparently ranks Thoughts using Soul Links, Tribe memberships, user interests, emotion affinity, and engagement freshness, with recommendation explanations.
3. **AI Content Moderation** (`/api/ai/moderate`, `/api/moderation/*`): Screens Thoughts and Reverberations, blocks severe policy violations, flags ambiguous content for human moderator review, and writes audit logs.
4. **VibeMatch: AI People Discovery** (`/api/ai/vibematch`): Matches Vibers by shared interests, common Tribes, and mutual Soul Links.
5. **AI Sentiment Analysis** (`/api/ai/sentiment`): Classifies text into Positive, Neutral, or Negative using VADER NLP (explicitly labeled as AI estimates).
6. **AI Creator Insights** (`/api/ai/insights`): Computes real metrics from stored Supabase data (Thoughts, Echoes, Reverberations, followers, timeline, sentiment distribution) and generates AI coaching tips.
7. **Smart AI Search** (`/api/search`): Semantic natural-language search using `SentenceTransformers` (`all-MiniLM-L6-v2`) + PostgreSQL `pgvector` (`match_posts` RPC) with lexical fallback across All, Posts, People, Tribes, and Hashtags.
8. **Vibe AI Assistant** (`/api/ai/assistant`): Conversational assistant supporting Gemini and Groq with automatic fallback.

---

## Project Structure

```
VibeNet/
├── backend/
│   ├── app/
│   │   ├── middleware/       # JWT verification (HS256 / JWKS / Supabase Auth)
│   │   ├── routes/           # Modular Flask blueprints
│   │   ├── services/         # AI gateway, search, feed, moderation, gamification
│   │   ├── utils/            # Validators and centralized error handlers
│   │   ├── __init__.py       # Flask app factory, CORS, rate limiting
│   │   └── config.py         # Environment-based configuration
│   ├── tests/                # Pytest suite
│   ├── requirements.txt
│   ├── .env.example
│   └── run.py
├── frontend/
│   ├── src/
│   │   ├── components/       # AppShell, ThoughtCard, ThoughtComposerModal, AuraBadge
│   │   ├── contexts/         # AuthContext, ThemeContext, ToastContext
│   │   ├── pages/            # Landing, Home, Explore, SmartSearch, Tribes, SoulLinks, VibeAI, Insights, etc.
│   │   ├── services/         # Axios API client & Supabase JS client
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── .env.example
│   ├── package.json
│   └── tailwind.config.js
└── supabase/
    └── migrations/
        ├── 001_initial_schema.sql
        └── 002_rls_and_functions.sql
```

---

## Setup Instructions

### 1. Database Setup (Supabase)
1. Create a Supabase project at [supabase.com](https://supabase.com).
2. Open the **SQL Editor** in your Supabase dashboard and run:
   - `supabase/migrations/001_initial_schema.sql`
   - `supabase/migrations/002_rls_and_functions.sql`
3. This creates all tables, enables `pgvector`, sets up Row Level Security (RLS), creates the `match_posts` RPC, and provisions the `vibenet-media` storage bucket.

### 2. Backend Setup (Python Flask)
```powershell
cd d:\VibeNet\backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
# Edit .env with your Supabase, Gemini, and Groq credentials
python run.py
```

#### Backend Environment Variables (`backend/.env`)
- **Mandatory**: `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`, `SUPABASE_JWT_SECRET`
- **Mandatory (at least one for LLM features, both recommended)**: `GEMINI_API_KEY`, `GROQ_API_KEY`
- **Optional**: `FLASK_ENV`, `FLASK_DEBUG`, `FLASK_SECRET_KEY`, `GEMINI_MODEL`, `GROQ_MODEL`, `FRONTEND_URL`, `EMBEDDING_MODEL`

### 3. Frontend Setup (React + Vite)
```powershell
cd d:\VibeNet\frontend
npm.cmd install
copy .env.example .env
# Edit .env with VITE_API_URL, VITE_SUPABASE_URL, and VITE_SUPABASE_ANON_KEY
npm.cmd run dev
```

---

## Running Tests & Quality Checks

### Backend Tests
```powershell
cd d:\VibeNet\backend
pytest -v
```

### Frontend Lint & Production Build
```powershell
cd d:\VibeNet\frontend
npm.cmd run lint
npm.cmd run build
```
