import { useEffect, useState } from 'react';
import { BarChart3, Sparkles, TrendingUp, Heart, MessageCircle, Users, Info } from 'lucide-react';
import AppShell from '../components/layout/AppShell';
import api from '../services/api';
import { useToast } from '../contexts/ToastContext';

export default function CreatorInsights() {
  const { showToast } = useToast();
  const [insights, setInsights] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      setLoading(true);
      try {
        const { data } = await api.get('/ai/insights?include_ai=true');
        setInsights(data);
      } catch (err) {
        showToast(err.message, 'error');
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [showToast]);

  const summary = insights?.summary || {};
  const sentiment = insights?.sentiment_distribution || {};
  const totalSent = (sentiment.Positive || 0) + (sentiment.Neutral || 0) + (sentiment.Negative || 0) || 1;
  const maxDayEng = Math.max(
    1,
    ...(insights?.timeline || []).map((d) => (d.echoes || 0) + (d.reverberations || 0))
  );

  return (
    <AppShell>
      <div className="space-y-5">
        <div className="glass-card p-5">
          <h1 className="font-display font-bold text-xl flex items-center gap-2">
            <BarChart3 className="w-5 h-5 text-cyan-400" />
            AI Creator Insights & Sentiment Analytics
          </h1>
          <p className="text-xs text-slate-400">
            Real-time analytics computed strictly from your published Thoughts, Echoes, and Reverberations.
          </p>
        </div>

        {loading ? (
          <div className="glass-card p-8 text-center text-sm text-slate-400">Computing creator metrics...</div>
        ) : (
          <>
            {/* KPI Grid */}
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              {[
                { label: 'Total Thoughts', val: summary.total_thoughts ?? 0, icon: TrendingUp, color: 'text-indigo-400' },
                { label: 'Total Echoes', val: summary.total_echoes ?? 0, icon: Heart, color: 'text-rose-400' },
                { label: 'Reverberations', val: summary.total_reverberations ?? 0, icon: MessageCircle, color: 'text-cyan-400' },
                { label: 'Soul Link Followers', val: summary.follower_count ?? 0, icon: Users, color: 'text-violet-400' },
              ].map((kpi) => {
                const Icon = kpi.icon;
                return (
                  <div key={kpi.label} className="glass-card p-4 space-y-1">
                    <div className="flex items-center justify-between text-xs text-slate-400">
                      <span>{kpi.label}</span>
                      <Icon className={`w-4 h-4 ${kpi.color}`} />
                    </div>
                    <p className="font-display font-bold text-2xl">{kpi.val}</p>
                  </div>
                );
              })}
            </div>

            {/* AI Sentiment Distribution */}
            <div className="glass-card p-5 space-y-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h2 className="font-display font-semibold text-base">Audience & Post Sentiment (AI Estimate)</h2>
                <span className="inline-flex items-center gap-1 text-[11px] text-slate-400">
                  <Info className="w-3.5 h-3.5" />
                  AI estimates only — not factual claims about emotional state
                </span>
              </div>
              <div className="grid grid-cols-3 gap-3 text-center">
                {[
                  { label: 'Positive', count: sentiment.Positive || 0, bar: 'bg-emerald-500' },
                  { label: 'Neutral', count: sentiment.Neutral || 0, bar: 'bg-slate-400' },
                  { label: 'Negative', count: sentiment.Negative || 0, bar: 'bg-rose-500' },
                ].map((s) => (
                  <div key={s.label} className="p-3 rounded-xl bg-slate-100/70 dark:bg-vibe-surface/70 space-y-2">
                    <p className="text-xs text-slate-400">{s.label}</p>
                    <p className="font-display font-bold text-xl">{s.count}</p>
                    <div className="h-1.5 rounded-full bg-slate-200 dark:bg-vibe-card overflow-hidden">
                      <div
                        className={`h-full ${s.bar}`}
                        style={{ width: `${Math.round((s.count / totalSent) * 100)}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Engagement Timeline */}
            <div className="glass-card p-5 space-y-3">
              <h2 className="font-display font-semibold text-base">Recent Engagement Timeline</h2>
              {(insights?.timeline || []).length === 0 ? (
                <p className="text-xs text-slate-400">Publish Thoughts to see daily engagement trends.</p>
              ) : (
                <div className="flex items-end gap-2 h-36 pt-4">
                  {insights.timeline.map((day) => {
                    const eng = (day.echoes || 0) + (day.reverberations || 0);
                    const pct = Math.max(10, Math.round((eng / maxDayEng) * 100));
                    return (
                      <div key={day.date} className="flex-1 flex flex-col items-center gap-1 h-full justify-end">
                        <div
                          className="w-full max-w-[32px] rounded-t-lg bg-gradient-to-t from-indigo-600 to-cyan-400 transition-all"
                          style={{ height: `${pct}%` }}
                          title={`${day.date}: ${day.thoughts} thoughts, ${eng} engagement`}
                        />
                        <span className="text-[10px] text-slate-400">{day.date.slice(5)}</span>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>

            {/* AI Coach Suggestions */}
            <div className="glass-card p-5 space-y-2 border-l-4 border-l-violet-500">
              <h2 className="font-display font-semibold text-base flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-violet-400" />
                AI-Generated Growth Suggestions
              </h2>
              {insights?.ai_suggestions ? (
                <p className="text-sm text-slate-700 dark:text-slate-200 whitespace-pre-wrap leading-relaxed">
                  {insights.ai_suggestions}
                </p>
              ) : (
                <p className="text-xs text-slate-400">
                  {insights?.ai_suggestions_error ||
                    'Publish at least one Thought and configure Gemini or Groq API keys to unlock AI Coach tips.'}
                </p>
              )}
            </div>

            {/* Top Performing Thoughts */}
            {(insights?.top_thoughts || []).length > 0 && (
              <div className="glass-card p-5 space-y-3">
                <h2 className="font-display font-semibold text-base">Top-Performing Thoughts</h2>
                <div className="space-y-2">
                  {insights.top_thoughts.map((t) => (
                    <div
                      key={t.id}
                      className="p-3 rounded-xl bg-slate-100/70 dark:bg-vibe-surface/70 flex items-center justify-between gap-3 text-xs"
                    >
                      <div className="min-w-0">
                        <p className="font-semibold truncate">{t.title}</p>
                        <p className="text-slate-400">
                          {t.emotion_tag} • AI Est: {t.sentiment_label}
                        </p>
                      </div>
                      <span className="font-semibold text-indigo-400 shrink-0">
                        {t.echoes} Echoes • {t.reverberations} Revs
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </>
        )}
      </div>
    </AppShell>
  );
}
