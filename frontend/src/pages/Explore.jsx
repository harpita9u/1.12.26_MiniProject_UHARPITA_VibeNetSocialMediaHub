import { useEffect, useState } from 'react';
import { Compass, Flame } from 'lucide-react';
import AppShell from '../components/layout/AppShell';
import ThoughtCard from '../components/posts/ThoughtCard';
import api from '../services/api';
import { useToast } from '../contexts/ToastContext';

const EMOTIONS = ['All', 'Joy', 'Curiosity', 'Nostalgia', 'Rage'];

export default function Explore() {
  const { showToast } = useToast();
  const [tab, setTab] = useState('trending');
  const [emotion, setEmotion] = useState('All');
  const [thoughts, setThoughts] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let mounted = true;
    async function load() {
      setLoading(true);
      try {
        if (tab === 'trending') {
          const { data } = await api.get('/trending?limit=20');
          if (mounted) setThoughts(data.trending || []);
        } else {
          const q = emotion !== 'All' ? `?emotion_tag=${emotion}` : '';
          const { data } = await api.get(`/posts${q}`);
          if (mounted) setThoughts(data.thoughts || []);
        }
      } catch (err) {
        if (mounted) showToast(err.message, 'error');
      } finally {
        if (mounted) setLoading(false);
      }
    }
    load();
    return () => {
      mounted = false;
    };
  }, [tab, emotion, showToast]);

  return (
    <AppShell>
      <div className="space-y-5">
        <div className="glass-card p-5 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h1 className="font-display font-bold text-xl flex items-center gap-2">
                <Compass className="w-5 h-5 text-cyan-400" />
                Explore VibeNet & Trending Realms
              </h1>
              <p className="text-xs text-slate-400">
                Discover popular Thoughts ranked by 24-hour engagement quality or filter by emotion.
              </p>
            </div>
            <div className="flex gap-2">
              <button
                onClick={() => setTab('trending')}
                className={`inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-semibold transition ${
                  tab === 'trending' ? 'bg-indigo-600 text-white' : 'bg-slate-100 dark:bg-vibe-surface text-slate-400'
                }`}
              >
                <Flame className="w-3.5 h-3.5 text-orange-400" />
                Trending Realms
              </button>
              <button
                onClick={() => setTab('latest')}
                className={`px-3.5 py-2 rounded-xl text-xs font-semibold transition ${
                  tab === 'latest' ? 'bg-indigo-600 text-white' : 'bg-slate-100 dark:bg-vibe-surface text-slate-400'
                }`}
              >
                Latest Thoughts
              </button>
            </div>
          </div>

          {tab === 'latest' && (
            <div className="flex flex-wrap gap-2">
              {EMOTIONS.map((em) => (
                <button
                  key={em}
                  onClick={() => setEmotion(em)}
                  className={`px-3 py-1 rounded-xl text-xs font-medium transition ${
                    emotion === em
                      ? 'bg-violet-600 text-white'
                      : 'bg-slate-100 dark:bg-vibe-surface text-slate-400 hover:text-slate-200'
                  }`}
                >
                  {em}
                </button>
              ))}
            </div>
          )}
        </div>

        {loading ? (
          <div className="glass-card p-8 text-center text-sm text-slate-400">Loading Realms...</div>
        ) : thoughts.length === 0 ? (
          <div className="glass-card p-8 text-center text-sm text-slate-400">
            No Thoughts found in this Realm yet.
          </div>
        ) : (
          <div className="space-y-4">
            {thoughts.map((t) => (
              <ThoughtCard
                key={t.id}
                thought={t}
                onDeleted={(id) => setThoughts((prev) => prev.filter((item) => item.id !== id))}
              />
            ))}
          </div>
        )}
      </div>
    </AppShell>
  );
}
