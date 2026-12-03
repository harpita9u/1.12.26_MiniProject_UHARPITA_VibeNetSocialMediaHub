import { useCallback, useEffect, useState } from 'react';
import { Sparkles, RefreshCw, Plus } from 'lucide-react';
import AppShell from '../components/layout/AppShell';
import ThoughtCard from '../components/posts/ThoughtCard';
import ThoughtComposerModal from '../components/posts/ThoughtComposerModal';
import api from '../services/api';
import { useToast } from '../contexts/ToastContext';

export default function Home() {
  const { showToast } = useToast();
  const [thoughts, setThoughts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [composerOpen, setComposerOpen] = useState(false);

  const loadFeed = useCallback(async () => {
    setLoading(true);
    try {
      const { data } = await api.get('/feed?limit=25');
      setThoughts(data.thoughts || []);
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setLoading(false);
    }
  }, [showToast]);

  useEffect(() => {
    loadFeed();
  }, [loadFeed]);

  return (
    <AppShell onThoughtCreated={(t) => setThoughts((prev) => [t, ...prev])}>
      <div className="space-y-5">
        {/* Personalized Feed Header + Quick Create */}
        <div className="glass-card p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h1 className="font-display font-bold text-xl flex items-center gap-2">
              <Sparkles className="w-5 h-5 text-indigo-400" />
              Your Personalized Vibe Feed
            </h1>
            <p className="text-xs text-slate-400">
              Ranked by your Soul Links, Tribes, interests, and real-time resonance.
            </p>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={loadFeed}
              className="p-2.5 rounded-xl bg-slate-100 dark:bg-vibe-surface border border-slate-200 dark:border-vibe-border hover:border-indigo-500/50 transition"
              title="Refresh Feed"
            >
              <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
            </button>
            <button onClick={() => setComposerOpen(true)} className="vibe-btn-primary text-sm py-2">
              <Plus className="w-4 h-4" />
              Share Thought
            </button>
          </div>
        </div>

        {loading ? (
          <div className="space-y-4">
            {[1, 2, 3].map((i) => (
              <div key={i} className="glass-card p-5 h-40 animate-pulse bg-slate-200/40 dark:bg-vibe-card/50" />
            ))}
          </div>
        ) : thoughts.length === 0 ? (
          <div className="glass-card p-10 text-center space-y-3">
            <Sparkles className="w-10 h-10 text-indigo-400 mx-auto" />
            <h3 className="font-display font-semibold text-lg">Your Universe is Quiet</h3>
            <p className="text-sm text-slate-400 max-w-md mx-auto">
              Publish your first Thought, join a Tribe, or form Soul Links to light up your personalized feed!
            </p>
            <button onClick={() => setComposerOpen(true)} className="vibe-btn-primary text-sm">
              Create Your First Thought
            </button>
          </div>
        ) : (
          <div className="space-y-4">
            {thoughts.map((t) => (
              <ThoughtCard
                key={t.id}
                thought={t}
                onDeleted={(id) => setThoughts((prev) => prev.filter((item) => item.id !== id))}
                onEvolved={(newT) => setThoughts((prev) => [newT, ...prev])}
              />
            ))}
          </div>
        )}
      </div>

      {composerOpen && (
        <ThoughtComposerModal
          onClose={() => setComposerOpen(false)}
          onCreated={(t) => {
            setComposerOpen(false);
            setThoughts((prev) => [t, ...prev]);
          }}
        />
      )}
    </AppShell>
  );
}
