import { useEffect, useState } from 'react';
import { ShieldAlert, Check, Ban } from 'lucide-react';
import AppShell from '../components/layout/AppShell';
import api from '../services/api';
import { useToast } from '../contexts/ToastContext';

export default function Moderation() {
  const { showToast } = useToast();
  const [queue, setQueue] = useState({ flagged_posts: [], flagged_comments: [], pending_reports: [] });
  const [loading, setLoading] = useState(true);

  const loadQueue = async () => {
    setLoading(true);
    try {
      const { data } = await api.get('/moderation/queue');
      setQueue(data);
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadQueue();
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const handleDecision = async (targetType, targetId, decision) => {
    try {
      await api.post(`/moderation/review/${targetType}/${targetId}`, { decision });
      showToast(`Item marked as ${decision}`, 'success');
      loadQueue();
    } catch (err) {
      showToast(err.message, 'error');
    }
  };

  return (
    <AppShell>
      <div className="space-y-5">
        <div className="glass-card p-5">
          <h1 className="font-display font-bold text-xl flex items-center gap-2">
            <ShieldAlert className="w-5 h-5 text-rose-400" />
            Human Moderation Review Queue
          </h1>
          <p className="text-xs text-slate-400">
            Review AI-flagged Thoughts, Reverberations, and community safety reports.
          </p>
        </div>

        {loading ? (
          <div className="glass-card p-8 text-center text-sm text-slate-400">Loading moderation queue...</div>
        ) : (
          <div className="space-y-4">
            <div className="glass-card p-5 space-y-3">
              <h2 className="font-display font-semibold text-base">
                Flagged Thoughts ({queue.flagged_posts.length})
              </h2>
              {queue.flagged_posts.length === 0 ? (
                <p className="text-xs text-slate-400">No flagged Thoughts awaiting review.</p>
              ) : (
                queue.flagged_posts.map((p) => (
                  <div key={p.id} className="p-3 rounded-xl bg-slate-100 dark:bg-vibe-surface space-y-2 text-xs">
                    <p className="font-semibold">{p.title || 'Untitled Thought'}</p>
                    <p>{p.caption}</p>
                    <p className="text-amber-400">Reason: {p.moderation_reason}</p>
                    <div className="flex gap-2">
                      <button
                        onClick={() => handleDecision('post', p.id, 'approved')}
                        className="inline-flex items-center gap-1 px-3 py-1 rounded-lg bg-emerald-600 text-white"
                      >
                        <Check className="w-3.5 h-3.5" /> Approve
                      </button>
                      <button
                        onClick={() => handleDecision('post', p.id, 'blocked')}
                        className="inline-flex items-center gap-1 px-3 py-1 rounded-lg bg-rose-600 text-white"
                      >
                        <Ban className="w-3.5 h-3.5" /> Block
                      </button>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
}
