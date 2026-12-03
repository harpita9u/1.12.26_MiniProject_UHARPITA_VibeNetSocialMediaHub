import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { HeartHandshake, Sparkles, UserPlus, UserCheck } from 'lucide-react';
import AppShell from '../components/layout/AppShell';
import AuraBadge from '../components/common/AuraBadge';
import api from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import { useToast } from '../contexts/ToastContext';

export default function SoulLinks() {
  const { viber } = useAuth();
  const { showToast } = useToast();
  const [matches, setMatches] = useState([]);
  const [connections, setConnections] = useState({ followers: [], following: [], mutual: [] });
  const [tab, setTab] = useState('vibematch');
  const [loading, setLoading] = useState(true);

  const loadData = useCallback(async () => {
    if (!viber?.id) return;
    setLoading(true);
    try {
      const [mRes, cRes] = await Promise.all([
        api.get('/ai/vibematch?limit=12'),
        api.get(`/users/${viber.id}/connections`),
      ]);
      setMatches(mRes.data.matches || []);
      setConnections(cRes.data || { followers: [], following: [], mutual: [] });
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setLoading(false);
    }
  }, [viber?.id, showToast]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleFollow = async (targetId) => {
    try {
      const { data } = await api.post(`/users/${targetId}/follow`);
      showToast(data.following ? 'Soul Link formed! +5 Aura earned.' : 'Soul Link removed.', 'success');
      loadData();
    } catch (err) {
      showToast(err.message, 'error');
    }
  };

  return (
    <AppShell>
      <div className="space-y-5">
        <div className="glass-card p-5 space-y-4">
          <div>
            <h1 className="font-display font-bold text-xl flex items-center gap-2">
              <HeartHandshake className="w-5 h-5 text-cyan-400" />
              Soul Links & VibeMatch AI Discovery
            </h1>
            <p className="text-xs text-slate-400">
              Discover Vibers with shared interests, common Tribes, and mutual Soul Links.
            </p>
          </div>

          <div className="flex flex-wrap gap-2">
            {[
              { key: 'vibematch', label: `VibeMatch AI (${matches.length})` },
              { key: 'following', label: `Following (${connections.following.length})` },
              { key: 'followers', label: `Followers (${connections.followers.length})` },
              { key: 'mutual', label: `Mutual (${connections.mutual.length})` },
            ].map((t) => (
              <button
                key={t.key}
                onClick={() => setTab(t.key)}
                className={`px-3.5 py-1.5 rounded-xl text-xs font-semibold transition ${
                  tab === t.key ? 'bg-indigo-600 text-white' : 'bg-slate-100 dark:bg-vibe-surface text-slate-400'
                }`}
              >
                {t.label}
              </button>
            ))}
          </div>
        </div>

        {loading ? (
          <div className="glass-card p-8 text-center text-sm text-slate-400">Scanning VibeNet frequencies...</div>
        ) : tab === 'vibematch' ? (
          matches.length === 0 ? (
            <div className="glass-card p-8 text-center text-sm text-slate-400">
              No new VibeMatch suggestions right now. Add more interests in Settings!
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {matches.map((m) => (
                <div key={m.viber.id} className="glass-card p-5 flex flex-col justify-between gap-4">
                  <div className="space-y-2">
                    <div className="flex items-start justify-between gap-2">
                      <Link to={`/profile/${m.viber.id}`} className="font-display font-bold text-base hover:text-indigo-400">
                        {m.viber.display_name}
                        <span className="block text-xs font-normal text-slate-400">@{m.viber.username}</span>
                      </Link>
                      <AuraBadge level={m.viber.aura_level} color={m.viber.aura_color} />
                    </div>
                    <p className="text-xs text-slate-400 line-clamp-2">{m.viber.bio || 'Fellow VibeNet explorer'}</p>
                    <div className="p-2.5 rounded-xl bg-indigo-500/10 border border-indigo-500/20 text-xs text-indigo-300 flex items-start gap-2">
                      <Sparkles className="w-3.5 h-3.5 shrink-0 mt-0.5" />
                      <span>{m.explanation}</span>
                    </div>
                  </div>
                  <button onClick={() => handleFollow(m.viber.id)} className="vibe-btn-primary text-xs py-2 w-full">
                    <UserPlus className="w-3.5 h-3.5" />
                    Form Soul Link
                  </button>
                </div>
              ))}
            </div>
          )
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {(connections[tab] || []).length === 0 ? (
              <div className="glass-card p-8 text-center text-sm text-slate-400 col-span-2">
                No Vibers in this list yet.
              </div>
            ) : (
              connections[tab].map((u) => (
                <div key={u.id} className="glass-card p-4 flex items-center justify-between gap-3">
                  <Link to={`/profile/${u.id}`} className="min-w-0">
                    <p className="font-semibold text-sm truncate">{u.display_name}</p>
                    <p className="text-xs text-slate-400">@{u.username}</p>
                  </Link>
                  <div className="flex items-center gap-2">
                    <AuraBadge level={u.aura_level} color={u.aura_color} />
                    {tab === 'following' && (
                      <button
                        onClick={() => handleFollow(u.id)}
                        className="p-2 rounded-xl bg-slate-100 dark:bg-vibe-surface text-xs hover:text-rose-400"
                        title="Unfollow"
                      >
                        <UserCheck className="w-4 h-4" />
                      </button>
                    )}
                  </div>
                </div>
              ))
            )}
          </div>
        )}
      </div>
    </AppShell>
  );
}
