import { useEffect, useState } from 'react';
import { NavLink, Link, useNavigate } from 'react-router-dom';
import {
  Home,
  Compass,
  Sparkles,
  Users,
  HeartHandshake,
  Bell,
  MessageSquare,
  Bot,
  BarChart3,
  User,
  Settings,
  Search,
  Plus,
  Sun,
  Moon,
  LogOut,
  Flame,
  Trophy,
  Menu,
  X,
  ShieldAlert,
  Info,
} from 'lucide-react';
import { useAuth } from '../../contexts/AuthContext';
import { useTheme } from '../../contexts/ThemeContext';
import api from '../../services/api';
import AuraBadge from '../common/AuraBadge';
import ThoughtComposerModal from '../posts/ThoughtComposerModal';

const NAV_ITEMS = [
  { to: '/home', label: 'Home', icon: Home },
  { to: '/explore', label: 'Explore', icon: Compass },
  { to: '/search', label: 'Smart AI Search', icon: Sparkles },
  { to: '/tribes', label: 'Tribes', icon: Users },
  { to: '/soul-links', label: 'Soul Links', icon: HeartHandshake },
  { to: '/notifications', label: 'Notifications', icon: Bell },
  { to: '/messages', label: 'Messages', icon: MessageSquare },
  { to: '/vibe-ai', label: 'Vibe AI', icon: Bot },
  { to: '/insights', label: 'Creator Insights', icon: BarChart3 },
  { to: '/profile', label: 'Profile', icon: User },
  { to: '/settings', label: 'Settings', icon: Settings },
  { to: '/about', label: 'About', icon: Info },
];

export default function AppShell({ children, onThoughtCreated }) {
  const { viber, signOut } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const navigate = useNavigate();

  const [globalQuery, setGlobalQuery] = useState('');
  const [composerOpen, setComposerOpen] = useState(false);
  const [mobileNavOpen, setMobileNavOpen] = useState(false);
  const [unreadCount, setUnreadCount] = useState(0);
  const [trending, setTrending] = useState([]);
  const [leaderboard, setLeaderboard] = useState([]);
  const [popularTribes, setPopularTribes] = useState([]);
  const [vibematches, setVibematches] = useState([]);

  useEffect(() => {
    let mounted = true;
    async function loadSidebarData() {
      try {
        const [notifRes, trendRes, lbRes, tribeRes, matchRes] = await Promise.allSettled([
          api.get('/notifications'),
          api.get('/trending?limit=4'),
          api.get('/profiles/leaderboard?limit=5'),
          api.get('/tribes'),
          api.get('/ai/vibematch?limit=3'),
        ]);
        if (!mounted) return;
        if (notifRes.status === 'fulfilled') setUnreadCount(notifRes.value.data.unread_count || 0);
        if (trendRes.status === 'fulfilled') setTrending(trendRes.value.data.trending || []);
        if (lbRes.status === 'fulfilled') setLeaderboard(lbRes.value.data.leaderboard || []);
        if (tribeRes.status === 'fulfilled') setPopularTribes((tribeRes.value.data.tribes || []).slice(0, 3));
        if (matchRes.status === 'fulfilled') setVibematches(matchRes.value.data.matches || []);
      } catch {
        // Non-fatal sidebar load
      }
    }
    loadSidebarData();
    return () => {
      mounted = false;
    };
  }, []);

  const handleGlobalSearch = (e) => {
    e.preventDefault();
    if (globalQuery.trim()) {
      navigate(`/search?q=${encodeURIComponent(globalQuery.trim())}`);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-vibe-navy text-slate-900 dark:text-slate-100">
      {/* Top Navigation */}
      <header className="sticky top-0 z-30 border-b border-slate-200/80 dark:border-vibe-border/80 bg-white/85 dark:bg-vibe-navy/85 backdrop-blur-xl">
        <div className="max-w-[1440px] mx-auto px-4 h-16 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setMobileNavOpen(!mobileNavOpen)}
              className="lg:hidden p-2 rounded-xl hover:bg-slate-200/60 dark:hover:bg-vibe-surface"
              aria-label="Toggle navigation"
            >
              {mobileNavOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>
            <Link to="/home" className="flex items-center gap-2.5">
              <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-violet-600 via-indigo-600 to-cyan-500 flex items-center justify-center shadow-glow-sm">
                <Sparkles className="w-5 h-5 text-white" />
              </div>
              <div className="hidden sm:block">
                <span className="font-display font-bold text-lg tracking-tight vibe-gradient-text">VibeNet</span>
                <p className="text-[10px] uppercase tracking-widest text-slate-400 leading-none">Find Your Tribe</p>
              </div>
            </Link>
          </div>

          <form onSubmit={handleGlobalSearch} className="flex-1 max-w-md hidden md:block">
            <div className="relative">
              <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={globalQuery}
                onChange={(e) => setGlobalQuery(e.target.value)}
                placeholder="Smart AI Search: thoughts, vibers, tribes..."
                className="vibe-input pl-10 py-2"
              />
            </div>
          </form>

          <div className="flex items-center gap-2 sm:gap-3">
            <button onClick={() => setComposerOpen(true)} className="vibe-btn-primary text-sm py-2 px-3.5">
              <Plus className="w-4 h-4" />
              <span className="hidden sm:inline">Create Thought</span>
            </button>

            <Link
              to="/notifications"
              className="relative p-2.5 rounded-xl bg-slate-100 dark:bg-vibe-surface border border-slate-200 dark:border-vibe-border hover:border-indigo-500/50 transition"
              aria-label="Notifications"
            >
              <Bell className="w-4 h-4" />
              {unreadCount > 0 && (
                <span className="absolute -top-1 -right-1 w-4 h-4 rounded-full bg-rose-500 text-white text-[10px] font-bold flex items-center justify-center">
                  {unreadCount > 9 ? '9+' : unreadCount}
                </span>
              )}
            </Link>

            <button
              onClick={toggleTheme}
              className="p-2.5 rounded-xl bg-slate-100 dark:bg-vibe-surface border border-slate-200 dark:border-vibe-border hover:border-indigo-500/50 transition"
              aria-label="Toggle theme"
            >
              {theme === 'dark' ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4 text-indigo-600" />}
            </button>

            <Link to="/profile" className="flex items-center gap-2 pl-1">
              <div
                className="w-9 h-9 rounded-full bg-gradient-to-br from-indigo-500 to-violet-600 flex items-center justify-center text-white font-semibold text-sm ring-2"
                style={{ '--tw-ring-color': viber?.aura_color || '#6366f1' }}
              >
                {viber?.display_name?.[0]?.toUpperCase() || 'V'}
              </div>
            </Link>
          </div>
        </div>
      </header>

      {/* Main 3-Column Layout */}
      <div className="max-w-[1440px] mx-auto px-4 py-6 pb-24 lg:pb-6 grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left Sidebar */}
        <aside
          className={`${
            mobileNavOpen ? 'block' : 'hidden'
          } lg:block lg:col-span-3 xl:col-span-2 space-y-4`}
        >
          <nav className="glass-card p-3 space-y-1 sticky top-22">
            {NAV_ITEMS.map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.to}
                  to={item.to}
                  onClick={() => setMobileNavOpen(false)}
                  className={({ isActive }) =>
                    `flex items-center justify-between px-3 py-2.5 rounded-xl text-sm font-medium transition ${
                      isActive
                        ? 'bg-gradient-to-r from-violet-600/20 to-indigo-600/20 text-indigo-500 dark:text-indigo-300 border border-indigo-500/30'
                        : 'text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-vibe-surface'
                    }`
                  }
                >
                  <span className="flex items-center gap-3">
                    <Icon className="w-4 h-4" />
                    {item.label}
                  </span>
                  {item.to === '/notifications' && unreadCount > 0 && (
                    <span className="px-1.5 py-0.5 text-[10px] rounded-full bg-rose-500 text-white">
                      {unreadCount}
                    </span>
                  )}
                </NavLink>
              );
            })}

            {(viber?.role === 'moderator' || viber?.role === 'admin') && (
              <NavLink
                to="/moderation"
                onClick={() => setMobileNavOpen(false)}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition ${
                    isActive
                      ? 'bg-rose-500/20 text-rose-400 border border-rose-500/30'
                      : 'text-rose-400 hover:bg-rose-500/10'
                  }`
                }
              >
                <ShieldAlert className="w-4 h-4" />
                Moderation Queue
              </NavLink>
            )}

            <button
              onClick={signOut}
              className="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium text-slate-500 hover:text-rose-400 hover:bg-rose-500/10 transition mt-2"
            >
              <LogOut className="w-4 h-4" />
              Sign Out
            </button>
          </nav>

          {viber && (
            <div className="glass-card p-4 space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs text-slate-400 uppercase tracking-wider">Your Aura</span>
                <AuraBadge
                  level={viber.aura_level}
                  color={viber.aura_color}
                  points={viber.aura_points}
                  tierName={viber.aura_tier_name}
                />
              </div>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                {viber.aura_tier_name || 'Indigo Spark'} • Earn Aura by sharing Thoughts & joining Tribes.
              </p>
            </div>
          )}
        </aside>

        {/* Main Content */}
        <main className="lg:col-span-9 xl:col-span-7 min-w-0">{children}</main>

        {/* Right Sidebar */}
        <aside className="hidden xl:block xl:col-span-3 space-y-5">
          {/* Trending Realms */}
          <div className="glass-card p-4 space-y-3">
            <div className="flex items-center justify-between">
              <h3 className="font-display font-semibold text-sm flex items-center gap-2">
                <Flame className="w-4 h-4 text-orange-400" />
                Trending Realms (24h)
              </h3>
              <Link to="/explore" className="text-xs text-indigo-400 hover:underline">
                See all
              </Link>
            </div>
            {trending.length === 0 ? (
              <p className="text-xs text-slate-400">No trending Thoughts yet. Be the first to spark a Realm!</p>
            ) : (
              <div className="space-y-2.5">
                {trending.map((t) => (
                  <Link
                    key={t.id}
                    to={`/explore`}
                    className="block p-2.5 rounded-xl bg-slate-100/70 dark:bg-vibe-surface/70 hover:border-indigo-500/40 border border-transparent transition"
                  >
                    <p className="text-xs font-medium line-clamp-2">{t.title || t.caption}</p>
                    <div className="flex items-center gap-2 mt-1 text-[11px] text-slate-400">
                      <span>@{t.author?.username || 'viber'}</span>
                      <span>• {t.total_echoes} Echoes</span>
                      <span>• {t.reverberation_count} Revs</span>
                    </div>
                  </Link>
                ))}
              </div>
            )}
          </div>

          {/* VibeMatch Suggested Soul Links */}
          <div className="glass-card p-4 space-y-3">
            <div className="flex items-center justify-between">
              <h3 className="font-display font-semibold text-sm flex items-center gap-2">
                <HeartHandshake className="w-4 h-4 text-cyan-400" />
                VibeMatch Suggestions
              </h3>
              <Link to="/soul-links" className="text-xs text-indigo-400 hover:underline">
                Explore
              </Link>
            </div>
            {vibematches.length === 0 ? (
              <p className="text-xs text-slate-400">Add interests in Settings to discover Soul Links.</p>
            ) : (
              <div className="space-y-2.5">
                {vibematches.map((m) => (
                  <Link
                    key={m.viber.id}
                    to={`/profile/${m.viber.id}`}
                    className="flex items-center justify-between gap-2 p-2 rounded-xl hover:bg-slate-100 dark:hover:bg-vibe-surface transition"
                  >
                    <div className="min-w-0">
                      <p className="text-xs font-semibold truncate">{m.viber.display_name}</p>
                      <p className="text-[11px] text-slate-400 truncate">{m.explanation}</p>
                    </div>
                    <AuraBadge level={m.viber.aura_level} color={m.viber.aura_color} />
                  </Link>
                ))}
              </div>
            )}
          </div>

          {/* Popular Tribes */}
          <div className="glass-card p-4 space-y-3">
            <div className="flex items-center justify-between">
              <h3 className="font-display font-semibold text-sm flex items-center gap-2">
                <Users className="w-4 h-4 text-violet-400" />
                Popular Tribes
              </h3>
              <Link to="/tribes" className="text-xs text-indigo-400 hover:underline">
                Browse
              </Link>
            </div>
            {popularTribes.length === 0 ? (
              <p className="text-xs text-slate-400">No Tribes created yet.</p>
            ) : (
              <div className="space-y-2">
                {popularTribes.map((tr) => (
                  <Link
                    key={tr.id}
                    to={`/tribes`}
                    className="flex items-center justify-between p-2 rounded-xl hover:bg-slate-100 dark:hover:bg-vibe-surface transition"
                  >
                    <div className="min-w-0">
                      <p className="text-xs font-semibold truncate">{tr.name}</p>
                      <p className="text-[11px] text-slate-400">{tr.category}</p>
                    </div>
                    <span className="text-[11px] text-indigo-400 font-medium">{tr.member_count} members</span>
                  </Link>
                ))}
              </div>
            )}
          </div>

          {/* Aura Leaderboard */}
          <div className="glass-card p-4 space-y-3">
            <h3 className="font-display font-semibold text-sm flex items-center gap-2">
              <Trophy className="w-4 h-4 text-amber-400" />
              Aura Leaderboard
            </h3>
            {leaderboard.length === 0 ? (
              <p className="text-xs text-slate-400">Leaderboard updates as Vibers earn Aura.</p>
            ) : (
              <div className="space-y-2">
                {leaderboard.map((l) => (
                  <Link
                    key={l.id}
                    to={`/profile/${l.id}`}
                    className="flex items-center justify-between text-xs p-1.5 rounded-lg hover:bg-slate-100 dark:hover:bg-vibe-surface"
                  >
                    <span className="flex items-center gap-2 truncate">
                      <span className="font-bold text-slate-400 w-4">#{l.rank}</span>
                      <span className="font-medium truncate">{l.display_name}</span>
                    </span>
                    <span className="font-semibold" style={{ color: l.aura_color }}>
                      {l.aura_points}
                    </span>
                  </Link>
                ))}
              </div>
            )}
          </div>
        </aside>
      </div>

      {/* Mobile Bottom Navigation */}
      <nav className="lg:hidden fixed bottom-0 inset-x-0 z-30 border-t border-slate-200/80 dark:border-vibe-border/80 bg-white/95 dark:bg-vibe-navy/95 backdrop-blur-xl px-2 py-1.5 flex items-center justify-around">
        {[
          { to: '/home', label: 'Home', icon: Home },
          { to: '/explore', label: 'Explore', icon: Compass },
          { to: '/search', label: 'AI Search', icon: Sparkles },
          { to: '/vibe-ai', label: 'Vibe AI', icon: Bot },
          { to: '/profile', label: 'Profile', icon: User },
        ].map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `flex flex-col items-center gap-0.5 px-3 py-1 rounded-xl text-[10px] font-medium transition ${
                  isActive ? 'text-indigo-500 dark:text-indigo-300' : 'text-slate-500 dark:text-slate-400'
                }`
              }
            >
              <Icon className="w-4 h-4" />
              <span>{item.label}</span>
            </NavLink>
          );
        })}
      </nav>

      {composerOpen && (
        <ThoughtComposerModal
          onClose={() => setComposerOpen(false)}
          onCreated={(newThought) => {
            setComposerOpen(false);
            if (onThoughtCreated) onThoughtCreated(newThought);
          }}
        />
      )}
    </div>
  );
}
