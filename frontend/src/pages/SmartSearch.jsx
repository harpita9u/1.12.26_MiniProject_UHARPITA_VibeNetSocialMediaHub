import { useCallback, useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { Sparkles, Search, Trash2, History, Users, Hash } from 'lucide-react';
import AppShell from '../components/layout/AppShell';
import ThoughtCard from '../components/posts/ThoughtCard';
import AuraBadge from '../components/common/AuraBadge';
import api from '../services/api';
import { useToast } from '../contexts/ToastContext';

const TABS = [
  { key: 'all', label: 'All' },
  { key: 'posts', label: 'Posts' },
  { key: 'people', label: 'People' },
  { key: 'tribes', label: 'Tribes' },
  { key: 'hashtags', label: 'Hashtags' },
];

export default function SmartSearch() {
  const { showToast } = useToast();
  const [searchParams, setSearchParams] = useSearchParams();
  const [query, setQuery] = useState(searchParams.get('q') || '');
  const [tab, setTab] = useState(searchParams.get('tab') || 'all');
  const [emotionFilter, setEmotionFilter] = useState('');
  const [results, setResults] = useState(null);
  const [suggestions, setSuggestions] = useState({ trending_hashtags: [], suggested_queries: [] });
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);

  const loadMeta = useCallback(async () => {
    try {
      const [sugRes, histRes] = await Promise.allSettled([
        api.get('/search/suggestions'),
        api.get('/search/history'),
      ]);
      if (sugRes.status === 'fulfilled') setSuggestions(sugRes.value.data);
      if (histRes.status === 'fulfilled') setHistory(histRes.value.data.history || []);
    } catch {
      // Non-fatal
    }
  }, []);

  const executeSearch = useCallback(
    async (qText, activeTab = tab, emotion = emotionFilter) => {
      if (!qText.trim()) return;
      setLoading(true);
      try {
        const params = new URLSearchParams({ q: qText.trim(), tab: activeTab });
        if (emotion) params.set('emotion_tag', emotion);
        const { data } = await api.get(`/search?${params.toString()}`);
        setResults(data);
        loadMeta();
      } catch (err) {
        showToast(err.message, 'error');
      } finally {
        setLoading(false);
      }
    },
    [tab, emotionFilter, showToast, loadMeta]
  );

  useEffect(() => {
    loadMeta();
    const initialQ = searchParams.get('q');
    if (initialQ) {
      executeSearch(initialQ, searchParams.get('tab') || 'all');
    }
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!query.trim()) return;
    setSearchParams({ q: query.trim(), tab });
    executeSearch(query, tab, emotionFilter);
  };

  const handleClearHistory = async () => {
    try {
      await api.delete('/search/history');
      setHistory([]);
      showToast('Search history cleared', 'success');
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
              <Sparkles className="w-5 h-5 text-violet-400" />
              Smart AI Search
            </h1>
            <p className="text-xs text-slate-400">
              Ask in natural language — powered by SentenceTransformers embeddings & pgvector semantic retrieval.
            </p>
          </div>

          <form onSubmit={handleSubmit} className="flex flex-col sm:flex-row gap-2">
            <div className="relative flex-1">
              <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder='Try: "Show me posts from students learning machine learning"'
                className="vibe-input pl-10"
              />
            </div>
            <select
              value={emotionFilter}
              onChange={(e) => setEmotionFilter(e.target.value)}
              className="vibe-input sm:w-36 text-xs"
            >
              <option value="">All Emotions</option>
              <option value="Joy">Joy</option>
              <option value="Curiosity">Curiosity</option>
              <option value="Nostalgia">Nostalgia</option>
              <option value="Rage">Rage</option>
            </select>
            <button type="submit" disabled={loading} className="vibe-btn-primary text-sm">
              {loading ? 'Searching...' : 'Search'}
            </button>
          </form>

          {/* Unified Search Tabs */}
          <div className="flex flex-wrap gap-2">
            {TABS.map((t) => (
              <button
                key={t.key}
                onClick={() => {
                  setTab(t.key);
                  if (query.trim()) executeSearch(query, t.key, emotionFilter);
                }}
                className={`px-3.5 py-1.5 rounded-xl text-xs font-semibold transition ${
                  tab === t.key
                    ? 'bg-indigo-600 text-white'
                    : 'bg-slate-100 dark:bg-vibe-surface text-slate-400 hover:text-slate-200'
                }`}
              >
                {t.label}
              </button>
            ))}
          </div>

          {/* Suggested Natural-Language Queries */}
          {!results && suggestions.suggested_queries?.length > 0 && (
            <div className="space-y-2 pt-2">
              <p className="text-xs font-medium text-slate-400">Try asking:</p>
              <div className="flex flex-wrap gap-2">
                {suggestions.suggested_queries.map((sq) => (
                  <button
                    key={sq}
                    onClick={() => {
                      setQuery(sq);
                      executeSearch(sq, tab, emotionFilter);
                    }}
                    className="text-left text-xs px-3 py-1.5 rounded-xl bg-indigo-500/10 text-indigo-400 border border-indigo-500/25 hover:bg-indigo-500/20 transition"
                  >
                    {sq}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Search History */}
          {history.length > 0 && (
            <div className="pt-2 border-t border-slate-200/70 dark:border-vibe-border/70">
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs text-slate-400 flex items-center gap-1.5">
                  <History className="w-3.5 h-3.5" /> Recent Searches
                </span>
                <button
                  onClick={handleClearHistory}
                  className="text-xs text-rose-400 hover:underline inline-flex items-center gap-1"
                >
                  <Trash2 className="w-3 h-3" /> Clear History
                </button>
              </div>
              <div className="flex flex-wrap gap-1.5">
                {history.slice(0, 8).map((h) => (
                  <button
                    key={h.id}
                    onClick={() => {
                      setQuery(h.query);
                      executeSearch(h.query, tab, emotionFilter);
                    }}
                    className="px-2.5 py-1 rounded-lg text-xs bg-slate-100 dark:bg-vibe-surface text-slate-400 hover:text-slate-200"
                  >
                    {h.query}
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Search Results */}
        {results && (
          <div className="space-y-5">
            <div className="flex items-center justify-between text-xs text-slate-400 px-1">
              <span>
                Search mode:{' '}
                <strong className="text-indigo-400">
                  {results.search_mode === 'semantic_pgvector' ? 'Semantic Vector (pgvector)' : 'Hybrid / Keyword'}
                </strong>
              </span>
            </div>

            {results.posts?.length > 0 && (
              <div className="space-y-3">
                <h2 className="font-display font-semibold text-sm text-slate-400 uppercase tracking-wider">
                  Thoughts ({results.posts.length})
                </h2>
                {results.posts.map((p) => (
                  <ThoughtCard key={p.id} thought={p} />
                ))}
              </div>
            )}

            {results.people?.length > 0 && (
              <div className="glass-card p-4 space-y-3">
                <h2 className="font-display font-semibold text-sm text-slate-400 uppercase tracking-wider">
                  Vibers ({results.people.length})
                </h2>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  {results.people.map((person) => (
                    <Link
                      key={person.id}
                      to={`/profile/${person.id}`}
                      className="p-3 rounded-xl bg-slate-100/70 dark:bg-vibe-surface/70 flex items-center justify-between hover:border-indigo-500/40 border border-transparent transition"
                    >
                      <div>
                        <p className="font-semibold text-sm">{person.display_name}</p>
                        <p className="text-xs text-slate-400">@{person.username}</p>
                      </div>
                      <AuraBadge level={person.aura_level} color={person.aura_color} />
                    </Link>
                  ))}
                </div>
              </div>
            )}

            {results.tribes?.length > 0 && (
              <div className="glass-card p-4 space-y-3">
                <h2 className="font-display font-semibold text-sm text-slate-400 uppercase tracking-wider flex items-center gap-1.5">
                  <Users className="w-4 h-4" /> Tribes ({results.tribes.length})
                </h2>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  {results.tribes.map((tr) => (
                    <Link
                      key={tr.id}
                      to="/tribes"
                      className="p-3 rounded-xl bg-slate-100/70 dark:bg-vibe-surface/70 space-y-1 hover:border-indigo-500/40 border border-transparent transition"
                    >
                      <p className="font-semibold text-sm">{tr.name}</p>
                      <p className="text-xs text-slate-400 line-clamp-2">{tr.description}</p>
                    </Link>
                  ))}
                </div>
              </div>
            )}

            {results.hashtags?.length > 0 && (
              <div className="glass-card p-4 space-y-3">
                <h2 className="font-display font-semibold text-sm text-slate-400 uppercase tracking-wider flex items-center gap-1.5">
                  <Hash className="w-4 h-4" /> Hashtags
                </h2>
                <div className="flex flex-wrap gap-2">
                  {results.hashtags.map((ht) => (
                    <button
                      key={ht.id}
                      onClick={() => {
                        setQuery(`#${ht.tag}`);
                        executeSearch(`#${ht.tag}`, 'posts');
                      }}
                      className="px-3 py-1 rounded-xl text-xs bg-indigo-500/15 text-indigo-400"
                    >
                      #{ht.tag} ({ht.usage_count})
                    </button>
                  ))}
                </div>
              </div>
            )}

            {!results.posts?.length &&
              !results.people?.length &&
              !results.tribes?.length &&
              !results.hashtags?.length && (
                <div className="glass-card p-8 text-center text-sm text-slate-400">
                  No matching Thoughts, Vibers, Tribes, or hashtags found for &ldquo;{query}&rdquo;.
                </div>
              )}
          </div>
        )}
      </div>
    </AppShell>
  );
}
