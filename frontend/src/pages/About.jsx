import { Link } from 'react-router-dom';
import {
  Sparkles,
  Target,
  Eye,
  Compass,
  MessageSquare,
  Heart,
  Users,
  HeartHandshake,
  Flame,
  Award,
  Wand2,
  ShieldCheck,
  Search,
  BarChart3,
  Bot,
  Cpu,
  Rocket,
  ArrowRight,
  Sun,
  Moon,
} from 'lucide-react';
import AppShell from '../components/layout/AppShell';
import AuraBadge from '../components/common/AuraBadge';
import { useAuth } from '../contexts/AuthContext';
import { useTheme } from '../contexts/ThemeContext';

const PLATFORM_FEATURES = [
  {
    name: 'Thoughts',
    icon: MessageSquare,
    desc: 'Express ideas, project milestones, and reflections with optional images, hashtags, and emotion tags (Joy, Curiosity, Nostalgia, Rage).',
  },
  {
    name: 'Echoes',
    icon: Heart,
    desc: 'Meaningful reactions—Like, Love, Fire, Mindblown, and Support—that signal resonance without duplicate spam.',
  },
  {
    name: 'Reverberations',
    icon: Sparkles,
    desc: 'Threaded comments and nested replies that turn individual Thoughts into collaborative conversations.',
  },
  {
    name: 'Soul Links',
    icon: HeartHandshake,
    desc: 'Authentic follower connections and direct messaging between Vibers who share curiosity and creative goals.',
  },
  {
    name: 'Tribes',
    icon: Users,
    desc: 'Topic-focused communities where Vibers gather around AI, software engineering, design, campus life, fitness, and more.',
  },
  {
    name: 'Realms',
    icon: Flame,
    desc: 'Dynamic 24-hour Trending Realms highlighting Thoughts with strong, recent engagement quality.',
  },
  {
    name: 'Vibe Levels & Aura Colors',
    icon: Sparkles,
    desc: 'Server-side Aura progression that evolves your visual Aura Color and Vibe Level as you contribute to the community.',
  },
  {
    name: 'Badges',
    icon: Award,
    desc: 'Achievement milestones awarded for publishing Thoughts, founding Tribes, weaving Soul Links, and reaching Aura tiers.',
  },
];

const AI_FEATURES = [
  {
    name: 'AI Post Generator',
    icon: Wand2,
    desc: 'Transforms brief ideas into structured Thoughts with tone control and suggested hashtags, always editable before publishing.',
  },
  {
    name: 'Personalized AI Feed',
    icon: Sparkles,
    desc: 'Ranks your home feed using Soul Links, Tribe memberships, declared interests, and transparent recommendation reasons.',
  },
  {
    name: 'AI Content Moderation',
    icon: ShieldCheck,
    desc: 'Screens user-generated text for abuse or spam, blocking severe violations and routing borderline cases to human review.',
  },
  {
    name: 'VibeMatch',
    icon: HeartHandshake,
    desc: 'Connects Vibers with shared interests, overlapping Tribes, and mutual Soul Links while respecting profile privacy.',
  },
  {
    name: 'Sentiment Analysis',
    icon: Bot,
    desc: 'Estimates Positive, Neutral, or Negative text sentiment on posts and comments, clearly labeled as automated AI estimates.',
  },
  {
    name: 'Creator Insights',
    icon: BarChart3,
    desc: 'Computes real engagement metrics, timelines, and AI coaching suggestions strictly from your stored activity data.',
  },
  {
    name: 'Smart AI Search',
    icon: Search,
    desc: 'Combines SentenceTransformers embeddings with PostgreSQL pgvector similarity and keyword matching across Thoughts, Vibers, and Tribes.',
  },
];

const TECH_STACK = [
  { name: 'React.js', role: 'Component-based interactive user interface and client routing' },
  { name: 'Tailwind CSS', role: 'Responsive dark/light design system with glassmorphism & glow accents' },
  { name: 'Flask', role: 'Modular Python REST API, JWT verification, rate limiting, and AI orchestration' },
  { name: 'Supabase', role: 'PostgreSQL database, pgvector semantic search, Auth, Storage, and Row Level Security' },
  { name: 'Google Gemini', role: 'Generative AI for Thought drafting, Vibe AI companion insights, and icebreakers' },
  { name: 'Groq', role: 'Low-latency LLM inference for smart replies, moderation checks, and automatic fallback' },
];

function AboutContent({ isAuthenticated }) {
  return (
    <div className="space-y-8">
      {/* Hero Section */}
      <section className="glass-card p-6 sm:p-10 relative overflow-hidden border-violet-500/30 shadow-glow-sm">
        <div className="absolute -top-24 -right-24 w-72 h-72 bg-violet-600/20 rounded-full blur-3xl pointer-events-none" />
        <div className="relative z-10 max-w-3xl space-y-4">
          <div className="inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-indigo-500/15 border border-indigo-500/30 text-indigo-500 dark:text-indigo-300 text-xs font-semibold tracking-widest uppercase">
            <Sparkles className="w-3.5 h-3.5" />
            WHERE EVERY VIBE FINDS ITS TRIBE
          </div>
          <h1 className="font-display font-bold text-3xl sm:text-5xl leading-tight">
            About <span className="vibe-gradient-text">VibeNetSocialMediaHub</span>
          </h1>
          <p className="text-sm sm:text-base text-slate-600 dark:text-slate-300 leading-relaxed">
            VibeNetSocialMediaHub is an AI-powered social networking universe designed for meaningful expression,
            interest-driven communities, and transparent discovery. Instead of chasing vanity metrics, Vibers share
            Thoughts, build Soul Links, explore Trending Realms, and grow their Aura alongside intelligent creative tools.
          </p>
          <div className="flex flex-wrap items-center gap-3 pt-1">
            <AuraBadge level={4} color="#8b5cf6" tierName="Astral Violet" />
            <span className="text-xs text-slate-500 dark:text-slate-400">
              Built with human-in-the-loop AI, Row Level Security, and dark/light theme support
            </span>
          </div>
        </div>
      </section>

      {/* Mission & Vision */}
      <section className="grid grid-cols-1 md:grid-cols-2 gap-5">
        <div className="glass-card p-6 space-y-3">
          <div className="w-10 h-10 rounded-xl bg-violet-500/15 border border-violet-500/30 flex items-center justify-center text-violet-400">
            <Target className="w-5 h-5" />
          </div>
          <h2 className="font-display font-bold text-xl">Our Mission</h2>
          <p className="text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
            To give creators, learners, and builders a calmer, smarter social space where every Thought is easy to
            discover by meaning—not just exact keywords—and where AI assists creativity without replacing human judgment.
          </p>
        </div>

        <div className="glass-card p-6 space-y-3">
          <div className="w-10 h-10 rounded-xl bg-cyan-500/15 border border-cyan-500/30 flex items-center justify-center text-cyan-400">
            <Eye className="w-5 h-5" />
          </div>
          <h2 className="font-display font-bold text-xl">Our Vision</h2>
          <p className="text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
            A digital social universe where communities form naturally around shared curiosity, progression feels
            rewarding through server-verified Aura, and users retain clarity and consent over how AI analyses their activity.
          </p>
        </div>
      </section>

      {/* What Makes VibeNet Different */}
      <section className="glass-card p-6 space-y-4">
        <div className="flex items-center gap-2.5">
          <Compass className="w-5 h-5 text-indigo-400" />
          <h2 className="font-display font-bold text-xl">What Makes VibeNet Different</h2>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-sm">
          <div className="p-4 rounded-xl bg-slate-100/80 dark:bg-vibe-surface/80 space-y-1.5">
            <h3 className="font-display font-semibold">Semantic Discovery</h3>
            <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">
              Natural-language Smart AI Search uses vector embeddings to surface relevant Thoughts even when exact words differ.
            </p>
          </div>
          <div className="p-4 rounded-xl bg-slate-100/80 dark:bg-vibe-surface/80 space-y-1.5">
            <h3 className="font-display font-semibold">Transparent AI</h3>
            <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">
              Feed rankings explain why a Thought was recommended, sentiment is labeled as an estimate, and analytics use real data.
            </p>
          </div>
          <div className="p-4 rounded-xl bg-slate-100/80 dark:bg-vibe-surface/80 space-y-1.5">
            <h3 className="font-display font-semibold">Fair Gamification</h3>
            <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">
              Aura points, Vibe Levels, Aura Colors, and Badges are calculated server-side with anti-duplication safeguards.
            </p>
          </div>
        </div>
      </section>

      {/* Platform Features */}
      <section className="space-y-4">
        <div>
          <h2 className="font-display font-bold text-2xl">Platform Features</h2>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            Core social primitives that power the VibeNet universe.
          </p>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {PLATFORM_FEATURES.map((feat) => {
            const Icon = feat.icon;
            return (
              <div key={feat.name} className="glass-card p-5 space-y-2.5 hover:border-indigo-500/40 transition">
                <div className="w-9 h-9 rounded-xl bg-indigo-500/15 border border-indigo-500/30 flex items-center justify-center text-indigo-400">
                  <Icon className="w-4 h-4" />
                </div>
                <h3 className="font-display font-semibold text-base">{feat.name}</h3>
                <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">{feat.desc}</p>
              </div>
            );
          })}
        </div>
      </section>

      {/* AI-Powered Features */}
      <section className="space-y-4">
        <div>
          <h2 className="font-display font-bold text-2xl">AI-Powered Features</h2>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            Seven integrated AI capabilities plus the Vibe AI Personal Growth Companion.
          </p>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {AI_FEATURES.map((ai) => {
            const Icon = ai.icon;
            return (
              <div key={ai.name} className="glass-card p-5 space-y-2.5 hover:border-violet-500/40 transition">
                <div className="w-9 h-9 rounded-xl bg-violet-500/15 border border-violet-500/30 flex items-center justify-center text-violet-400">
                  <Icon className="w-4 h-4" />
                </div>
                <h3 className="font-display font-semibold text-base">{ai.name}</h3>
                <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">{ai.desc}</p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Technology Stack */}
      <section className="glass-card p-6 space-y-4">
        <div className="flex items-center gap-2.5">
          <Cpu className="w-5 h-5 text-cyan-400" />
          <h2 className="font-display font-bold text-xl">Technology Stack</h2>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
          {TECH_STACK.map((tech) => (
            <div
              key={tech.name}
              className="p-4 rounded-xl bg-slate-100/80 dark:bg-vibe-surface/80 border border-slate-200/70 dark:border-vibe-border/70 space-y-1"
            >
              <p className="font-display font-semibold text-sm text-indigo-500 dark:text-indigo-300">{tech.name}</p>
              <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">{tech.role}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Our Future Vision */}
      <section className="glass-card p-6 space-y-3 border-l-4 border-l-indigo-500">
        <div className="flex items-center gap-2.5">
          <Rocket className="w-5 h-5 text-indigo-400" />
          <h2 className="font-display font-bold text-xl">Our Future Vision</h2>
        </div>
        <p className="text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
          As VibeNet grows, we aim to expand real-time Tribe collaborations, richer Thought Evolution trees, and deeper
          creator tools—while keeping privacy, Row Level Security, and transparent AI assistance at the core of every
          release.
        </p>
      </section>

      {/* Call to Action */}
      <section className="glass-card p-6 sm:p-8 text-center space-y-4 border-violet-500/30 shadow-glow-sm">
        <h2 className="font-display font-bold text-2xl sm:text-3xl">
          Ready to Find Your Tribe?
        </h2>
        <p className="text-sm text-slate-600 dark:text-slate-300 max-w-xl mx-auto">
          Join VibeNetSocialMediaHub to share your Thoughts, connect through Soul Links, and explore communities powered
          by Gemini, Groq, and semantic search.
        </p>
        <div className="flex flex-wrap justify-center gap-3 pt-1">
          {isAuthenticated ? (
            <>
              <Link to="/home" className="vibe-btn-primary text-sm px-6 py-2.5">
                Back to Vibe Feed <ArrowRight className="w-4 h-4" />
              </Link>
              <Link
                to="/vibe-ai"
                className="px-5 py-2.5 rounded-xl text-sm font-medium border border-slate-300 dark:border-vibe-border bg-white/80 dark:bg-vibe-surface/80 hover:border-indigo-500/50 transition"
              >
                Open Vibe AI
              </Link>
            </>
          ) : (
            <>
              <Link to="/register" className="vibe-btn-primary text-sm px-6 py-2.5">
                Join VibeNet <ArrowRight className="w-4 h-4" />
              </Link>
              <Link
                to="/login"
                className="px-5 py-2.5 rounded-xl text-sm font-medium border border-slate-300 dark:border-vibe-border bg-white/80 dark:bg-vibe-surface/80 hover:border-indigo-500/50 transition"
              >
                Sign In
              </Link>
            </>
          )}
        </div>
      </section>
    </div>
  );
}

export default function About() {
  const { isAuthenticated } = useAuth();
  const { theme, toggleTheme } = useTheme();

  if (isAuthenticated) {
    return (
      <AppShell>
        <AboutContent isAuthenticated />
      </AppShell>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 dark:bg-vibe-navy dark:text-slate-100">
      <header className="max-w-7xl mx-auto px-6 py-5 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-2.5">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-violet-600 via-indigo-600 to-cyan-500 flex items-center justify-center shadow-glow-sm">
            <Sparkles className="w-5 h-5 text-white" />
          </div>
          <span className="font-display font-bold text-xl vibe-gradient-text">VibeNet</span>
        </Link>
        <div className="flex items-center gap-3">
          <button
            onClick={toggleTheme}
            className="p-2.5 rounded-xl bg-white/80 dark:bg-vibe-surface border border-slate-200 dark:border-vibe-border hover:border-indigo-500/50 transition"
            aria-label="Toggle theme"
          >
            {theme === 'dark' ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4 text-indigo-600" />}
          </button>
          <Link to="/login" className="px-4 py-2 text-sm font-medium text-slate-600 dark:text-slate-300 hover:text-indigo-500 dark:hover:text-white">
            Sign In
          </Link>
          <Link to="/register" className="vibe-btn-primary text-sm">
            Join VibeNet
          </Link>
        </div>
      </header>
      <main className="max-w-6xl mx-auto px-4 sm:px-6 pb-16 pt-4">
        <AboutContent isAuthenticated={false} />
      </main>
    </div>
  );
}
