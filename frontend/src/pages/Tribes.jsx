import { useCallback, useEffect, useState } from 'react';
import { Users, Plus, X, ArrowLeft } from 'lucide-react';
import AppShell from '../components/layout/AppShell';
import ThoughtCard from '../components/posts/ThoughtCard';
import ThoughtComposerModal from '../components/posts/ThoughtComposerModal';
import api from '../services/api';
import { useToast } from '../contexts/ToastContext';

const CATEGORIES = ['All', 'AI & ML', 'Web Dev', 'Design', 'Gaming', 'Music', 'Career', 'General'];

export default function Tribes() {
  const { showToast } = useToast();
  const [tribes, setTribes] = useState([]);
  const [category, setCategory] = useState('All');
  const [loading, setLoading] = useState(true);
  const [createOpen, setCreateOpen] = useState(false);
  const [selectedTribe, setSelectedTribe] = useState(null);
  const [tribeDetail, setTribeDetail] = useState(null);
  const [composerOpen, setComposerOpen] = useState(false);

  // Create form
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [newCat, setNewCat] = useState('AI & ML');

  const loadTribes = useCallback(async () => {
    setLoading(true);
    try {
      const q = category !== 'All' ? `?category=${encodeURIComponent(category)}` : '';
      const { data } = await api.get(`/tribes${q}`);
      setTribes(data.tribes || []);
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setLoading(false);
    }
  }, [category, showToast]);

  useEffect(() => {
    loadTribes();
  }, [loadTribes]);

  const handleCreateTribe = async (e) => {
    e.preventDefault();
    try {
      const { data } = await api.post('/tribes', { name, description, category: newCat });
      setTribes((prev) => [data.tribe, ...prev]);
      setCreateOpen(false);
      setName('');
      setDescription('');
      showToast('Tribe created! +25 Aura earned.', 'success');
    } catch (err) {
      showToast(err.message, 'error');
    }
  };

  const handleToggleJoin = async (tribeId) => {
    try {
      const { data } = await api.post(`/tribes/${tribeId}/join`);
      setTribes((prev) =>
        prev.map((t) =>
          t.id === tribeId ? { ...t, is_member: data.joined, member_count: data.member_count } : t
        )
      );
      if (tribeDetail?.tribe?.id === tribeId) {
        setTribeDetail((prev) => ({
          ...prev,
          tribe: { ...prev.tribe, is_member: data.joined, member_count: data.member_count },
        }));
      }
      showToast(data.joined ? 'Joined Tribe! +10 Aura earned.' : 'Left Tribe.', 'success');
    } catch (err) {
      showToast(err.message, 'error');
    }
  };

  const openTribe = async (tribeId) => {
    setSelectedTribe(tribeId);
    try {
      const { data } = await api.get(`/tribes/${tribeId}`);
      setTribeDetail(data);
    } catch (err) {
      showToast(err.message, 'error');
    }
  };

  if (selectedTribe && tribeDetail) {
    const { tribe, members, thoughts } = tribeDetail;
    return (
      <AppShell>
        <div className="space-y-5">
          <div className="glass-card p-6 space-y-4">
            <button
              onClick={() => {
                setSelectedTribe(null);
                setTribeDetail(null);
              }}
              className="inline-flex items-center gap-1.5 text-xs text-indigo-400 hover:underline"
            >
              <ArrowLeft className="w-3.5 h-3.5" /> Back to all Tribes
            </button>
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div>
                <span className="text-xs px-2.5 py-0.5 rounded-full bg-violet-500/15 text-violet-400">
                  {tribe.category}
                </span>
                <h1 className="font-display font-bold text-2xl mt-2">{tribe.name}</h1>
                <p className="text-sm text-slate-400 mt-1">{tribe.description}</p>
                <p className="text-xs text-slate-400 mt-2">{tribe.member_count} Vibers in this Tribe</p>
              </div>
              <div className="flex gap-2">
                <button
                  onClick={() => handleToggleJoin(tribe.id)}
                  className={tribe.is_member ? 'px-4 py-2 rounded-xl text-sm border border-vibe-border' : 'vibe-btn-primary text-sm'}
                >
                  {tribe.is_member ? 'Leave Tribe' : 'Join Tribe'}
                </button>
                <button onClick={() => setComposerOpen(true)} className="vibe-btn-primary text-sm">
                  <Plus className="w-4 h-4" /> Post in Tribe
                </button>
              </div>
            </div>

            {members?.length > 0 && (
              <div className="pt-3 border-t border-slate-200/70 dark:border-vibe-border/70">
                <p className="text-xs text-slate-400 mb-2">Members:</p>
                <div className="flex flex-wrap gap-2">
                  {members.slice(0, 12).map((m) => (
                    <span key={m.id} className="px-2.5 py-1 rounded-lg text-xs bg-slate-100 dark:bg-vibe-surface">
                      @{m.username}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>

          <div className="space-y-4">
            {thoughts?.length === 0 ? (
              <div className="glass-card p-8 text-center text-sm text-slate-400">
                No Thoughts shared in this Tribe yet. Start the discussion!
              </div>
            ) : (
              thoughts.map((t) => <ThoughtCard key={t.id} thought={t} />)
            )}
          </div>
        </div>

        {composerOpen && (
          <ThoughtComposerModal
            defaultTribeId={tribe.id}
            onClose={() => setComposerOpen(false)}
            onCreated={(newT) => {
              setComposerOpen(false);
              setTribeDetail((prev) => ({ ...prev, thoughts: [newT, ...(prev.thoughts || [])] }));
            }}
          />
        )}
      </AppShell>
    );
  }

  return (
    <AppShell>
      <div className="space-y-5">
        <div className="glass-card p-5 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h1 className="font-display font-bold text-xl flex items-center gap-2">
                <Users className="w-5 h-5 text-violet-400" />
                Tribes — Communities
              </h1>
              <p className="text-xs text-slate-400">Find your Tribe, connect around shared passions, and earn Aura.</p>
            </div>
            <button onClick={() => setCreateOpen(true)} className="vibe-btn-primary text-sm">
              <Plus className="w-4 h-4" /> Create Tribe
            </button>
          </div>

          <div className="flex flex-wrap gap-2">
            {CATEGORIES.map((cat) => (
              <button
                key={cat}
                onClick={() => setCategory(cat)}
                className={`px-3 py-1 rounded-xl text-xs font-medium transition ${
                  category === cat
                    ? 'bg-indigo-600 text-white'
                    : 'bg-slate-100 dark:bg-vibe-surface text-slate-400 hover:text-slate-200'
                }`}
              >
                {cat}
              </button>
            ))}
          </div>
        </div>

        {loading ? (
          <div className="glass-card p-8 text-center text-sm text-slate-400">Loading Tribes...</div>
        ) : tribes.length === 0 ? (
          <div className="glass-card p-8 text-center text-sm text-slate-400">
            No Tribes in this category yet. Create the first one!
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {tribes.map((tr) => (
              <div key={tr.id} className="glass-card p-5 flex flex-col justify-between gap-4">
                <div className="space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-[11px] px-2.5 py-0.5 rounded-full bg-violet-500/15 text-violet-400 font-medium">
                      {tr.category}
                    </span>
                    <span className="text-xs text-slate-400">{tr.member_count} Vibers</span>
                  </div>
                  <h3
                    onClick={() => openTribe(tr.id)}
                    className="font-display font-bold text-lg cursor-pointer hover:text-indigo-400 transition"
                  >
                    {tr.name}
                  </h3>
                  <p className="text-xs text-slate-400 line-clamp-2">{tr.description}</p>
                </div>

                <div className="flex items-center gap-2">
                  <button
                    onClick={() => openTribe(tr.id)}
                    className="flex-1 py-2 rounded-xl text-xs font-semibold bg-slate-100 dark:bg-vibe-surface hover:bg-slate-200 dark:hover:bg-vibe-border transition"
                  >
                    Explore Tribe
                  </button>
                  <button
                    onClick={() => handleToggleJoin(tr.id)}
                    className={`px-4 py-2 rounded-xl text-xs font-semibold transition ${
                      tr.is_member
                        ? 'border border-vibe-border text-slate-400 hover:text-rose-400'
                        : 'vibe-btn-primary py-2'
                    }`}
                  >
                    {tr.is_member ? 'Joined' : 'Join'}
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {createOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4">
          <div className="glass-card w-full max-w-md p-6 space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="font-display font-bold text-lg">Create a New Tribe</h2>
              <button onClick={() => setCreateOpen(false)}>
                <X className="w-5 h-5" />
              </button>
            </div>
            <form onSubmit={handleCreateTribe} className="space-y-3">
              <input
                type="text"
                required
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="Tribe Name (e.g. Neural Pioneers)"
                className="vibe-input"
              />
              <select value={newCat} onChange={(e) => setNewCat(e.target.value)} className="vibe-input">
                {CATEGORIES.filter((c) => c !== 'All').map((c) => (
                  <option key={c} value={c}>
                    {c}
                  </option>
                ))}
              </select>
              <textarea
                rows={3}
                required
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="What is this Tribe about?"
                className="vibe-input"
              />
              <button type="submit" className="vibe-btn-primary w-full">
                Launch Tribe
              </button>
            </form>
          </div>
        </div>
      )}
    </AppShell>
  );
}
