import { useCallback, useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  Bot,
  Send,
  Sparkles,
  BookHeart,
  Compass,
  MessageCircleHeart,
  LayoutDashboard,
  ShieldCheck,
  Copy,
  RefreshCw,
  Info,
  Users,
  ArrowRight,
} from 'lucide-react';
import AppShell from '../components/layout/AppShell';
import AuraBadge from '../components/common/AuraBadge';
import api from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import { useToast } from '../contexts/ToastContext';

const QUICK_PROMPTS = [
  'Help me write a Thought about learning Python and building AI apps',
  'Suggest 5 hashtags for a post about Web Development and React',
  'Give me 3 creative Thought ideas for my tech community',
  'Explain how Aura levels and Tribes work on VibeNet',
];

const TABS = [
  { key: 'dashboard', label: 'AI Dashboard', icon: LayoutDashboard },
  { key: 'journal', label: 'Mood & Sentiment Journal', icon: BookHeart },
  { key: 'growth', label: 'Growth Picks', icon: Compass },
  { key: 'icebreakers', label: 'Icebreakers', icon: MessageCircleHeart },
  { key: 'chat', label: 'Vibe AI Chat', icon: Bot },
];

export default function VibeAI() {
  const { viber } = useAuth();
  const { showToast } = useToast();
  const navigate = useNavigate();

  const consentStorageKey = viber?.id ? `vibenet_companion_consent_${viber.id}` : null;
  const [consent, setConsent] = useState(() => {
    if (!consentStorageKey) return false;
    return localStorage.getItem(consentStorageKey) === 'true';
  });

  useEffect(() => {
    if (consentStorageKey) {
      setConsent(localStorage.getItem(consentStorageKey) === 'true');
    }
  }, [consentStorageKey]);

  const [activeTab, setActiveTab] = useState('dashboard');
  const [provider, setProvider] = useState('gemini');
  const [dashboard, setDashboard] = useState(null);
  const [dashLoading, setDashLoading] = useState(false);

  // Icebreakers state
  const [vibersList, setVibersList] = useState([]);
  const [targetUserId, setTargetUserId] = useState('');
  const [icebreakers, setIcebreakers] = useState([]);
  const [iceMeta, setIceMeta] = useState(null);
  const [iceLoading, setIceLoading] = useState(false);

  // Chat state
  const [input, setInput] = useState('');
  const [chatLoading, setChatLoading] = useState(false);
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content:
        'Hey Viber! I am Vibe AI — your Personal Growth Companion on VibeNet. Ask me to help draft a Thought, suggest hashtags, brainstorm Tribe topics, or reflect on your creative journey.',
    },
  ]);

  const loadDashboard = useCallback(
    async (hasConsent) => {
      if (!hasConsent) return;
      setDashLoading(true);
      try {
        const { data } = await api.get(`/ai/companion/dashboard?consent=true&provider=${provider}`);
        setDashboard(data);
      } catch (err) {
        showToast(err.message, 'error');
      } finally {
        setDashLoading(false);
      }
    },
    [provider, showToast]
  );

  useEffect(() => {
    if (consent) {
      loadDashboard(true);
    }
  }, [consent, loadDashboard]);

  useEffect(() => {
    api
      .get('/profiles?limit=25')
      .then(({ data }) => {
        const others = (data.profiles || []).filter((p) => p.id !== viber?.id);
        setVibersList(others);
      })
      .catch(() => {});
  }, [viber?.id]);

  const handleGrantConsent = () => {
    if (consentStorageKey) localStorage.setItem(consentStorageKey, 'true');
    setConsent(true);
    showToast('Personal activity analysis enabled for your Vibe AI Companion.', 'success');
  };

  const handleRevokeConsent = () => {
    if (consentStorageKey) localStorage.removeItem(consentStorageKey);
    setConsent(false);
    setDashboard(null);
    showToast('Consent withdrawn. Personal activity analysis paused.', 'info');
  };

  const handleGenerateIcebreakers = async () => {
    setIceLoading(true);
    try {
      const { data } = await api.post('/ai/companion/icebreakers', {
        target_user_id: targetUserId || null,
        provider,
      });
      setIcebreakers(data.icebreakers || []);
      setIceMeta(data);
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setIceLoading(false);
    }
  };

  const sendMessage = async (textToSend) => {
    const msg = (textToSend ?? input).trim();
    if (!msg || chatLoading) return;

    const updatedHistory = [...messages, { role: 'user', content: msg }];
    setMessages(updatedHistory);
    if (!textToSend) setInput('');
    setChatLoading(true);

    try {
      const { data } = await api.post('/ai/assistant', {
        message: msg,
        provider,
        history: updatedHistory,
      });
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: data.reply,
          meta: `${data.provider} • ${data.model}`,
        },
      ]);
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setChatLoading(false);
    }
  };

  const weeklyChart = dashboard?.weekly_chart || [];
  const maxWeeklyVal = Math.max(
    1,
    ...weeklyChart.map((d) => (d.thoughts || 0) + (d.comments_written || 0) + (d.engagement_received || 0))
  );
  const weeklySent = dashboard?.sentiment_journal?.weekly_trends || { Positive: 0, Neutral: 0, Negative: 0 };
  const monthlySent = dashboard?.sentiment_journal?.monthly_trends || { Positive: 0, Neutral: 0, Negative: 0 };

  return (
    <AppShell>
      <div className="space-y-5">
        {/* Hero Header */}
        <div className="glass-card p-5 relative overflow-hidden border-violet-500/30 shadow-glow-sm">
          <div className="absolute -right-12 -top-12 w-44 h-44 bg-violet-600/20 rounded-full blur-2xl pointer-events-none" />
          <div className="flex flex-wrap items-center justify-between gap-4 relative z-10">
            <div className="flex items-center gap-3">
              <div className="w-11 h-11 rounded-2xl bg-gradient-to-br from-violet-600 via-indigo-600 to-cyan-500 flex items-center justify-center text-white shadow-glow-sm">
                <Sparkles className="w-5 h-5" />
              </div>
              <div>
                <h1 className="font-display font-bold text-xl vibe-gradient-text">
                  Vibe AI — Personal Growth Companion
                </h1>
                <p className="text-xs text-slate-400">
                  Daily Vibe Reports, Mood & Sentiment Journal, Smart Replies, Icebreakers & Growth Picks
                </p>
              </div>
            </div>

            <div className="flex items-center gap-2">
              <select
                value={provider}
                onChange={(e) => setProvider(e.target.value)}
                className="text-xs rounded-xl px-3 py-2 bg-slate-100 dark:bg-vibe-surface border border-slate-200 dark:border-vibe-border"
                aria-label="Select AI Provider"
              >
                <option value="gemini">Gemini (Groq fallback)</option>
                <option value="groq">Groq (Gemini fallback)</option>
              </select>
              {consent && (
                <button
                  onClick={() => loadDashboard(true)}
                  disabled={dashLoading}
                  className="p-2 rounded-xl bg-slate-100 dark:bg-vibe-surface border border-slate-200 dark:border-vibe-border hover:border-violet-500/50 transition"
                  title="Refresh Companion Insights"
                >
                  <RefreshCw className={`w-4 h-4 ${dashLoading ? 'animate-spin text-violet-400' : ''}`} />
                </button>
              )}
            </div>
          </div>

          {/* Navigation Tabs */}
          <div className="flex flex-wrap gap-2 mt-4 pt-3 border-t border-slate-200/60 dark:border-vibe-border/60 relative z-10">
            {TABS.map((t) => {
              const Icon = t.icon;
              return (
                <button
                  key={t.key}
                  onClick={() => setActiveTab(t.key)}
                  className={`inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-semibold transition ${
                    activeTab === t.key
                      ? 'bg-gradient-to-r from-violet-600 to-indigo-600 text-white shadow-glow-sm'
                      : 'bg-slate-100 dark:bg-vibe-surface text-slate-500 dark:text-slate-300 hover:border-violet-500/40 border border-transparent'
                  }`}
                >
                  <Icon className="w-3.5 h-3.5" />
                  {t.label}
                </button>
              );
            })}
          </div>
        </div>

        {/* Consent Gate for Personal Activity Tabs */}
        {!consent && activeTab !== 'chat' && activeTab !== 'icebreakers' && (
          <div className="glass-card p-6 border-violet-500/40 space-y-4">
            <div className="flex items-start gap-3">
              <div className="w-10 h-10 rounded-xl bg-violet-500/15 border border-violet-500/30 flex items-center justify-center text-violet-400 shrink-0">
                <ShieldCheck className="w-5 h-5" />
              </div>
              <div className="space-y-1.5">
                <h2 className="font-display font-bold text-base">Your Privacy & Consent Come First</h2>
                <p className="text-xs text-slate-500 dark:text-slate-300 leading-relaxed">
                  To generate your Daily Vibe Report, Mood & Sentiment Journal, and personalized growth picks,
                  Vibe AI analyses only <strong>your own</strong> Thoughts, Reverberations, interests, and engagement metrics.
                  Other Vibers can never view your private insights, and you can withdraw consent at any time.
                </p>
              </div>
            </div>
            <div className="flex flex-wrap gap-3">
              <button onClick={handleGrantConsent} className="vibe-btn-primary text-xs py-2.5 px-5">
                <Sparkles className="w-4 h-4" />
                I Consent — Analyse My Activity
              </button>
              <button
                onClick={() => setActiveTab('chat')}
                className="px-4 py-2 rounded-xl text-xs font-medium bg-slate-100 dark:bg-vibe-surface border border-slate-200 dark:border-vibe-border"
              >
                Use Vibe AI Chat Instead
              </button>
            </div>
          </div>
        )}

        {/* TAB 1: AI DASHBOARD */}
        {activeTab === 'dashboard' && consent && (
          <div className="space-y-5">
            {dashLoading && !dashboard ? (
              <div className="glass-card p-8 text-center text-sm text-slate-400 animate-pulse">
                Synthesizing your Daily Vibe Report...
              </div>
            ) : dashboard ? (
              <>
                {/* Personalized Welcome & Daily Vibe Report */}
                <div className="glass-card p-5 space-y-3 border-l-4 border-l-violet-500">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <h2 className="font-display font-bold text-lg">
                      Welcome back, {dashboard.profile?.display_name || viber?.display_name || 'Viber'}!
                    </h2>
                    <button onClick={handleRevokeConsent} className="text-[11px] text-slate-400 hover:text-rose-400">
                      Withdraw Consent
                    </button>
                  </div>
                  {dashboard.daily_report?.summary_text ? (
                    <p className="text-sm text-slate-700 dark:text-slate-200 leading-relaxed">
                      {dashboard.daily_report.summary_text}
                    </p>
                  ) : (
                    <p className="text-xs text-slate-400">
                      {dashboard.daily_report?.error || 'Publish a Thought to unlock your AI Daily Vibe Report.'}
                    </p>
                  )}
                  {dashboard.daily_report?.provider && (
                    <p className="text-[10px] text-violet-400">Generated via {dashboard.daily_report.provider}</p>
                  )}
                </div>

                {/* Real Metrics Row */}
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                  {[
                    { label: 'Thoughts (7d)', val: dashboard.daily_report?.metrics?.weekly_thoughts ?? 0 },
                    { label: 'Reverberations (7d)', val: dashboard.daily_report?.metrics?.weekly_comments ?? 0 },
                    { label: 'Echoes Received', val: dashboard.daily_report?.metrics?.total_echoes_received ?? 0 },
                    { label: 'Aura Points', val: dashboard.daily_report?.metrics?.aura_points ?? 0 },
                  ].map((m) => (
                    <div key={m.label} className="glass-card p-4">
                      <p className="text-xs text-slate-400">{m.label}</p>
                      <p className="font-display font-bold text-2xl mt-1 text-indigo-400">{m.val}</p>
                    </div>
                  ))}
                </div>

                {/* Weekly Activity & Engagement Chart + Sentiment Snapshot */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="glass-card p-5 space-y-3">
                    <h3 className="font-display font-semibold text-sm">Weekly Activity & Engagement (7 Days)</h3>
                    <div className="flex items-end gap-2 h-36 pt-4">
                      {weeklyChart.map((d) => {
                        const total = (d.thoughts || 0) + (d.comments_written || 0) + (d.engagement_received || 0);
                        const pct = total === 0 ? 6 : Math.max(14, Math.round((total / maxWeeklyVal) * 100));
                        return (
                          <div key={d.date} className="flex-1 flex flex-col items-center gap-1 h-full justify-end">
                            <div
                              className="w-full max-w-[28px] rounded-t-lg bg-gradient-to-t from-violet-600 to-cyan-400 transition-all"
                              style={{ height: `${pct}%` }}
                              title={`${d.date}: ${d.thoughts} Thoughts, ${d.comments_written} Comments, ${d.engagement_received} Engagement`}
                            />
                            <span className="text-[10px] text-slate-400">{d.date.slice(5)}</span>
                          </div>
                        );
                      })}
                    </div>
                  </div>

                  <div className="glass-card p-5 space-y-3">
                    <h3 className="font-display font-semibold text-sm">Weekly Sentiment Snapshot (Estimate)</h3>
                    <div className="grid grid-cols-3 gap-2 text-center pt-2">
                      {[
                        { label: 'Positive', val: weeklySent.Positive || 0, cls: 'text-emerald-400' },
                        { label: 'Neutral', val: weeklySent.Neutral || 0, cls: 'text-slate-300' },
                        { label: 'Negative', val: weeklySent.Negative || 0, cls: 'text-rose-400' },
                      ].map((s) => (
                        <div key={s.label} className="p-3 rounded-xl bg-slate-100/70 dark:bg-vibe-surface/70">
                          <p className="text-[11px] text-slate-400">{s.label}</p>
                          <p className={`font-display font-bold text-xl mt-1 ${s.cls}`}>{s.val}</p>
                        </div>
                      ))}
                    </div>
                    <p className="text-[11px] text-slate-400 flex items-start gap-1.5 pt-1">
                      <Info className="w-3.5 h-3.5 shrink-0 mt-0.5 text-violet-400" />
                      <span>{dashboard.sentiment_journal?.disclaimer}</span>
                    </p>
                  </div>
                </div>
              </>
            ) : null}
          </div>
        )}

        {/* TAB 2: MOOD & SENTIMENT JOURNAL */}
        {activeTab === 'journal' && consent && (
          <div className="space-y-4">
            <div className="glass-card p-5 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h2 className="font-display font-bold text-lg">Mood & Sentiment Journal</h2>
                <span className="text-[11px] px-2.5 py-1 rounded-full bg-violet-500/15 text-violet-300 border border-violet-500/30">
                  Text Sentiment Estimate Only
                </span>
              </div>
              <p className="text-xs text-slate-400">
                {dashboard?.sentiment_journal?.disclaimer ||
                  'This is an automated estimate of text sentiment, not a mental health assessment.'}
              </p>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div className="p-4 rounded-xl bg-slate-100/70 dark:bg-vibe-surface/70 space-y-2">
                  <p className="text-xs font-semibold text-slate-400 uppercase">Weekly Trend (7d)</p>
                  <div className="flex justify-between text-xs">
                    <span className="text-emerald-400">Positive: {weeklySent.Positive || 0}</span>
                    <span className="text-slate-400">Neutral: {weeklySent.Neutral || 0}</span>
                    <span className="text-rose-400">Negative: {weeklySent.Negative || 0}</span>
                  </div>
                </div>
                <div className="p-4 rounded-xl bg-slate-100/70 dark:bg-vibe-surface/70 space-y-2">
                  <p className="text-xs font-semibold text-slate-400 uppercase">Monthly Trend (30d)</p>
                  <div className="flex justify-between text-xs">
                    <span className="text-emerald-400">Positive: {monthlySent.Positive || 0}</span>
                    <span className="text-slate-400">Neutral: {monthlySent.Neutral || 0}</span>
                    <span className="text-rose-400">Negative: {monthlySent.Negative || 0}</span>
                  </div>
                </div>
              </div>
            </div>

            <div className="glass-card p-5 space-y-3">
              <h3 className="font-display font-semibold text-base">Recent Reflections & Posts</h3>
              {(dashboard?.sentiment_journal?.entries || []).length === 0 ? (
                <p className="text-xs text-slate-400">
                  No Thoughts or Reverberations yet. Share a Thought to begin your sentiment journal.
                </p>
              ) : (
                <div className="space-y-2.5">
                  {dashboard.sentiment_journal.entries.map((entry) => (
                    <div
                      key={`${entry.type}-${entry.id}`}
                      className="p-3 rounded-xl bg-slate-100/70 dark:bg-vibe-surface/70 flex items-center justify-between gap-3 text-xs"
                    >
                      <div className="min-w-0">
                        <span className="text-[10px] uppercase tracking-wider text-indigo-400 font-semibold">
                          {entry.type} • {new Date(entry.created_at).toLocaleDateString()}
                        </span>
                        <p className="text-slate-700 dark:text-slate-200 truncate mt-0.5">{entry.excerpt}</p>
                      </div>
                      <span
                        className={`px-2.5 py-1 rounded-full text-[11px] font-medium shrink-0 ${
                          entry.sentiment_label === 'Positive'
                            ? 'bg-emerald-500/15 text-emerald-400'
                            : entry.sentiment_label === 'Negative'
                              ? 'bg-rose-500/15 text-rose-400'
                              : 'bg-slate-500/15 text-slate-400'
                        }`}
                      >
                        {entry.sentiment_label}
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}

        {/* TAB 3: GROWTH RECOMMENDATIONS */}
        {activeTab === 'growth' && consent && (
          <div className="space-y-5">
            {/* Recommended Tribes */}
            <div className="glass-card p-5 space-y-3">
              <h2 className="font-display font-semibold text-base flex items-center gap-2">
                <Users className="w-4 h-4 text-violet-400" /> Recommended Tribes for Your Growth
              </h2>
              {(dashboard?.growth_recommendations?.tribes || []).length === 0 ? (
                <p className="text-xs text-slate-400">You have joined all currently available Tribes!</p>
              ) : (
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  {dashboard.growth_recommendations.tribes.map((tr) => (
                    <Link
                      key={tr.id}
                      to="/tribes"
                      className="p-3.5 rounded-xl bg-slate-100/70 dark:bg-vibe-surface/70 border border-transparent hover:border-violet-500/40 transition space-y-1"
                    >
                      <p className="font-semibold text-sm">{tr.name}</p>
                      <p className="text-xs text-indigo-400">{tr.reason}</p>
                      <p className="text-[11px] text-slate-400 line-clamp-2">{tr.description}</p>
                    </Link>
                  ))}
                </div>
              )}
            </div>

            {/* Recommended Vibers / Creators */}
            <div className="glass-card p-5 space-y-3">
              <h2 className="font-display font-semibold text-base">Recommended Vibers & Creators</h2>
              {(dashboard?.growth_recommendations?.vibers || []).length === 0 ? (
                <p className="text-xs text-slate-400">Add interests in Settings to unlock personalized creator matches.</p>
              ) : (
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  {dashboard.growth_recommendations.vibers.map((m) => (
                    <Link
                      key={m.viber.id}
                      to={`/profile/${m.viber.id}`}
                      className="p-3.5 rounded-xl bg-slate-100/70 dark:bg-vibe-surface/70 flex items-center justify-between gap-2 hover:border-violet-500/40 border border-transparent transition"
                    >
                      <div className="min-w-0">
                        <p className="font-semibold text-sm truncate">{m.viber.display_name}</p>
                        <p className="text-xs text-indigo-400 truncate">{m.explanation}</p>
                      </div>
                      <AuraBadge level={m.viber.aura_level} color={m.viber.aura_color} />
                    </Link>
                  ))}
                </div>
              )}
            </div>

            {/* Recommended Thoughts */}
            <div className="glass-card p-5 space-y-3">
              <h2 className="font-display font-semibold text-base">Recommended Thoughts to Explore</h2>
              {(dashboard?.growth_recommendations?.thoughts || []).length === 0 ? (
                <p className="text-xs text-slate-400">No Thoughts available yet.</p>
              ) : (
                <div className="space-y-2.5">
                  {dashboard.growth_recommendations.thoughts.map((th) => (
                    <Link
                      key={th.id}
                      to="/explore"
                      className="block p-3.5 rounded-xl bg-slate-100/70 dark:bg-vibe-surface/70 hover:border-violet-500/40 border border-transparent transition"
                    >
                      <p className="text-xs text-violet-400 font-medium">{th.recommendation_reason}</p>
                      <p className="font-semibold text-sm mt-0.5">{th.title || th.caption.slice(0, 70)}</p>
                      <p className="text-xs text-slate-400 mt-0.5">by @{th.author?.username || 'viber'}</p>
                    </Link>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}

        {/* TAB 4: CONVERSATION ICEBREAKERS */}
        {activeTab === 'icebreakers' && (
          <div className="glass-card p-5 space-y-4">
            <div>
              <h2 className="font-display font-bold text-lg">Conversation Icebreakers</h2>
              <p className="text-xs text-slate-400">
                Generate personalized starter questions based on shared interests with a Viber.
              </p>
            </div>

            <div className="flex flex-col sm:flex-row gap-3">
              <select
                value={targetUserId}
                onChange={(e) => setTargetUserId(e.target.value)}
                className="vibe-input flex-1 text-xs"
              >
                <option value="">General Icebreakers (based on your interests)</option>
                {vibersList.map((u) => (
                  <option key={u.id} value={u.id}>
                    {u.display_name} (@{u.username})
                  </option>
                ))}
              </select>
              <button
                onClick={handleGenerateIcebreakers}
                disabled={iceLoading}
                className="vibe-btn-primary text-xs py-2.5 px-5 shrink-0"
              >
                <Sparkles className="w-4 h-4" />
                {iceLoading ? 'Generating...' : 'Generate Icebreakers'}
              </button>
            </div>

            {iceMeta?.shared_interests?.length > 0 && (
              <p className="text-xs text-indigo-400">
                Shared interests with {iceMeta.target_name}: {iceMeta.shared_interests.join(', ')}
              </p>
            )}

            {icebreakers.length > 0 && (
              <div className="space-y-2.5 pt-2">
                {icebreakers.map((q, idx) => (
                  <div
                    key={idx}
                    className="p-3.5 rounded-xl bg-slate-100/80 dark:bg-vibe-surface/80 flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-sm"
                  >
                    <p className="text-slate-700 dark:text-slate-200">{q}</p>
                    <div className="flex items-center gap-2 shrink-0">
                      <button
                        onClick={() => {
                          navigator.clipboard.writeText(q);
                          showToast('Icebreaker copied!', 'success');
                        }}
                        className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg text-xs bg-white dark:bg-vibe-card border border-slate-200 dark:border-vibe-border"
                      >
                        <Copy className="w-3.5 h-3.5" /> Copy
                      </button>
                      <button
                        onClick={() => navigate('/messages', { state: { prefill: q, peerId: targetUserId } })}
                        className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg text-xs bg-indigo-600 text-white"
                      >
                        Use in Messages <ArrowRight className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* TAB 5: VIBE AI CHAT */}
        {activeTab === 'chat' && (
          <div className="glass-card flex flex-col h-[560px] overflow-hidden">
            <div className="flex-1 overflow-y-auto p-4 space-y-3">
              {messages.map((m, idx) => (
                <div key={idx} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                  <div
                    className={`max-w-[85%] sm:max-w-[75%] rounded-2xl px-4 py-3 text-sm whitespace-pre-wrap ${
                      m.role === 'user'
                        ? 'bg-gradient-to-r from-violet-600 to-indigo-600 text-white'
                        : 'bg-slate-100 dark:bg-vibe-surface text-slate-800 dark:text-slate-200 border border-slate-200/70 dark:border-vibe-border/70'
                    }`}
                  >
                    <p className="leading-relaxed">{m.content}</p>
                    {m.meta && <p className="text-[10px] opacity-60 mt-1.5">via {m.meta}</p>}
                  </div>
                </div>
              ))}
              {chatLoading && (
                <div className="flex justify-start">
                  <div className="px-4 py-2.5 rounded-2xl bg-slate-100 dark:bg-vibe-surface text-xs text-slate-400 flex items-center gap-2">
                    <Sparkles className="w-3.5 h-3.5 animate-spin text-indigo-400" />
                    Vibe AI is thinking...
                  </div>
                </div>
              )}
            </div>

            <div className="px-4 py-2 border-t border-slate-200/60 dark:border-vibe-border/60 flex gap-2 overflow-x-auto">
              {QUICK_PROMPTS.map((qp) => (
                <button
                  key={qp}
                  onClick={() => sendMessage(qp)}
                  className="shrink-0 text-xs px-3 py-1.5 rounded-xl bg-indigo-500/10 text-indigo-500 dark:text-indigo-300 border border-indigo-500/20 hover:bg-indigo-500/20 transition"
                >
                  {qp}
                </button>
              ))}
            </div>

            <form
              onSubmit={(e) => {
                e.preventDefault();
                sendMessage();
              }}
              className="p-4 border-t border-slate-200/80 dark:border-vibe-border/80 flex gap-2"
            >
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Ask Vibe AI anything..."
                className="vibe-input"
              />
              <button type="submit" disabled={chatLoading} className="vibe-btn-primary px-4">
                <Send className="w-4 h-4" />
              </button>
            </form>
          </div>
        )}
      </div>
    </AppShell>
  );
}
