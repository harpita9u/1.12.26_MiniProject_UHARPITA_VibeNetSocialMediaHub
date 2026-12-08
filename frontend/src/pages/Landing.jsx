import { Link } from 'react-router-dom';
import { Sparkles, Users, Search, Bot, ShieldCheck, BarChart3, Flame, ArrowRight, Sun, Moon } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';
import { useTheme } from '../contexts/ThemeContext';

const FEATURES = [
  { icon: Sparkles, title: 'AI Post Generator', desc: 'Turn quick ideas into engaging Thoughts with tone control and smart hashtags.' },
  { icon: Search, title: 'Smart AI Search', desc: 'Semantic natural-language discovery powered by embeddings and pgvector.' },
  { icon: Users, title: 'VibeMatch Discovery', desc: 'Find Vibers who share your interests, Tribes, and learning goals.' },
  { icon: Bot, title: 'Vibe AI Assistant', desc: 'Conversational creative partner powered by Gemini and Groq.' },
  { icon: BarChart3, title: 'AI Creator Insights', desc: 'Real analytics, sentiment estimates, and data-backed growth suggestions.' },
  { icon: ShieldCheck, title: 'AI Content Moderation', desc: 'Proactive safety screening with human moderator review.' },
];

export default function Landing() {
  const { isAuthenticated } = useAuth();
  const { theme, toggleTheme } = useTheme();

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 dark:bg-vibe-navy dark:text-slate-100 relative overflow-hidden">
      <div className="absolute -top-40 -left-40 w-96 h-96 bg-violet-600/20 dark:bg-violet-600/25 rounded-full blur-3xl pointer-events-none" />
      <div className="absolute top-1/3 -right-32 w-96 h-96 bg-cyan-500/15 dark:bg-cyan-500/20 rounded-full blur-3xl pointer-events-none" />

      <header className="max-w-7xl mx-auto px-6 py-5 flex items-center justify-between relative z-10">
        <div className="flex items-center gap-2.5">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-violet-600 via-indigo-600 to-cyan-500 flex items-center justify-center shadow-glow">
            <Sparkles className="w-5 h-5 text-white" />
          </div>
          <span className="font-display font-bold text-xl vibe-gradient-text">VibeNet</span>
        </div>
        <div className="flex items-center gap-3">
          <Link to="/about" className="px-3 py-2 text-sm font-medium text-slate-600 dark:text-slate-300 hover:text-indigo-500 dark:hover:text-white">
            About
          </Link>
          <button
            onClick={toggleTheme}
            className="p-2.5 rounded-xl bg-white/80 dark:bg-vibe-surface border border-slate-200 dark:border-vibe-border hover:border-indigo-500/50 transition"
            aria-label="Toggle theme"
          >
            {theme === 'dark' ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4 text-indigo-600" />}
          </button>
          {isAuthenticated ? (
            <Link to="/home" className="vibe-btn-primary text-sm">
              Enter Universe <ArrowRight className="w-4 h-4" />
            </Link>
          ) : (
            <>
              <Link to="/login" className="px-4 py-2 text-sm font-medium text-slate-600 dark:text-slate-300 hover:text-indigo-500 dark:hover:text-white">
                Sign In
              </Link>
              <Link to="/register" className="vibe-btn-primary text-sm">
                Join VibeNet
              </Link>
            </>
          )}
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 pt-14 pb-24 relative z-10">
        <div className="text-center max-w-3xl mx-auto space-y-6">
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-indigo-500/15 border border-indigo-500/30 text-indigo-600 dark:text-indigo-300 text-xs font-semibold tracking-wider uppercase">
            <Flame className="w-3.5 h-3.5 text-orange-400" />
            Where Every Vibe Finds Its Tribe
          </div>
          <h1 className="font-display font-bold text-4xl sm:text-6xl leading-tight">
            A Next-Gen Social Universe Powered by <span className="vibe-gradient-text">Intelligent AI</span>
          </h1>
          <p className="text-slate-600 dark:text-slate-300 text-base sm:text-lg max-w-2xl mx-auto">
            Share Thoughts, spark Echoes and Reverberations, build Soul Links, level up your Aura,
            and discover communities through semantic Smart AI Search.
          </p>
          <div className="flex flex-wrap justify-center gap-4 pt-2">
            <Link to={isAuthenticated ? '/home' : '/register'} className="vibe-btn-primary px-6 py-3 text-base">
              Start Your Journey <ArrowRight className="w-4 h-4" />
            </Link>
            <Link
              to="/login"
              className="px-6 py-3 rounded-xl font-medium border border-slate-300 dark:border-vibe-border bg-white/80 dark:bg-vibe-surface/80 hover:border-indigo-500/60 transition"
            >
              Sign In as Viber
            </Link>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5 mt-20">
          {FEATURES.map((f) => {
            const Icon = f.icon;
            return (
              <div key={f.title} className="glass-card p-6 space-y-3 hover:border-indigo-500/40 transition">
                <div className="w-10 h-10 rounded-xl bg-indigo-500/15 border border-indigo-500/30 flex items-center justify-center text-indigo-400">
                  <Icon className="w-5 h-5" />
                </div>
                <h3 className="font-display font-semibold text-lg">{f.title}</h3>
                <p className="text-sm text-slate-400 leading-relaxed">{f.desc}</p>
              </div>
            );
          })}
        </div>
      </main>
    </div>
  );
}
