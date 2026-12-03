import { useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Heart,
  Flame,
  Zap,
  Sparkles,
  ThumbsUp,
  MessageCircle,
  GitBranch,
  Share2,
  Trash2,
  Flag,
  Send,
  Wand2,
} from 'lucide-react';
import api from '../../services/api';
import { useAuth } from '../../contexts/AuthContext';
import { useToast } from '../../contexts/ToastContext';
import AuraBadge from '../common/AuraBadge';
import ThoughtComposerModal from './ThoughtComposerModal';

const ECHO_TYPES = [
  { key: 'like', label: 'Like', icon: ThumbsUp, color: 'text-blue-400' },
  { key: 'love', label: 'Love', icon: Heart, color: 'text-rose-400' },
  { key: 'fire', label: 'Fire', icon: Flame, color: 'text-orange-400' },
  { key: 'mindblown', label: 'Mindblown', icon: Zap, color: 'text-amber-400' },
  { key: 'support', label: 'Support', icon: Sparkles, color: 'text-emerald-400' },
];

const EMOTION_BADGE_STYLES = {
  Joy: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
  Curiosity: 'bg-cyan-500/15 text-cyan-400 border-cyan-500/30',
  Nostalgia: 'bg-amber-500/15 text-amber-400 border-amber-500/30',
  Rage: 'bg-rose-500/15 text-rose-400 border-rose-500/30',
};

export default function ThoughtCard({ thought, onDeleted, onEvolved }) {
  const { viber } = useAuth();
  const { showToast } = useToast();

  const [echoCounts, setEchoCounts] = useState(thought.echo_counts || {});
  const [userEchoes, setUserEchoes] = useState(thought.user_echoes || []);
  const [showComments, setShowComments] = useState(false);
  const [comments, setComments] = useState([]);
  const [loadingComments, setLoadingComments] = useState(false);
  const [commentText, setCommentText] = useState('');
  const [replyTo, setReplyTo] = useState(null);
  const [revCount, setRevCount] = useState(thought.reverberation_count || 0);
  const [evolveOpen, setEvolveOpen] = useState(false);
  const [aiEvolving, setAiEvolving] = useState(false);
  const [smartReplies, setSmartReplies] = useState([]);
  const [smartReplyLoading, setSmartReplyLoading] = useState(false);

  const isOwner = viber?.id === thought.author_id;

  const handleToggleEcho = async (reactionType) => {
    try {
      const { data } = await api.post(`/posts/${thought.id}/reactions`, { reaction_type: reactionType });
      setEchoCounts(data.echo_counts || {});
      setUserEchoes(data.user_echoes || []);
    } catch (err) {
      showToast(err.message, 'error');
    }
  };

  const loadComments = async () => {
    if (showComments) {
      setShowComments(false);
      return;
    }
    setShowComments(true);
    setLoadingComments(true);
    try {
      const { data } = await api.get(`/posts/${thought.id}/comments`);
      setComments(data.reverberations || []);
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setLoadingComments(false);
    }
  };

  const handleAddComment = async (e) => {
    e.preventDefault();
    if (!commentText.trim()) return;
    try {
      const { data } = await api.post(`/posts/${thought.id}/comments`, {
        content: commentText.trim(),
        parent_comment_id: replyTo?.id || null,
      });
      setComments((prev) => [...prev, data.reverberation]);
      setRevCount((c) => c + 1);
      setCommentText('');
      setReplyTo(null);
      setSmartReplies([]);
    } catch (err) {
      showToast(err.message, 'error');
    }
  };

  const handleSmartReplies = async () => {
    setSmartReplyLoading(true);
    try {
      const targetText = replyTo?.content || `${thought.title ? thought.title + ': ' : ''}${thought.caption}`;
      const { data } = await api.post('/ai/companion/smart-replies', {
        target_text: targetText,
        context_type: 'comment',
      });
      setSmartReplies(data.suggestions || []);
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setSmartReplyLoading(false);
    }
  };

  const handleDeleteComment = async (cid) => {
    try {
      await api.delete(`/comments/${cid}`);
      setComments((prev) => prev.filter((c) => c.id !== cid));
      setRevCount((c) => Math.max(c - 1, 0));
    } catch (err) {
      showToast(err.message, 'error');
    }
  };

  const handleDeletePost = async () => {
    try {
      await api.delete(`/posts/${thought.id}`);
      showToast('Thought deleted', 'success');
      if (onDeleted) onDeleted(thought.id);
    } catch (err) {
      showToast(err.message, 'error');
    }
  };

  const handleReport = async () => {
    try {
      await api.post('/moderation/reports', {
        target_type: 'post',
        target_id: thought.id,
        reason: 'Reported by Viber for community safety review',
      });
      showToast('Report submitted for human moderator review.', 'info');
    } catch (err) {
      showToast(err.message, 'error');
    }
  };

  const handleShare = async () => {
    try {
      await api.post(`/posts/${thought.id}/share`);
      navigator.clipboard.writeText(`${window.location.origin}/explore`);
      showToast('Thought link copied & share recorded!', 'success');
    } catch (err) {
      showToast(err.message, 'error');
    }
  };

  const handleAiEvolvePreview = async () => {
    setAiEvolving(true);
    try {
      const { data } = await api.post('/ai/evolve-thought', { post_id: thought.id, angle: 'follow-up perspective' });
      showToast(`AI suggested: "${data.draft?.title || data.draft?.caption?.slice(0, 60)}..." — click Evolve to edit & publish!`, 'info');
      setEvolveOpen(true);
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setAiEvolving(false);
    }
  };

  return (
    <article className="glass-card p-5 space-y-3.5 transition hover:border-indigo-500/30">
      {/* Recommendation or Relevance Reason */}
      {(thought.recommendation_reason || thought.relevance_reason) && (
        <div className="flex items-center gap-1.5 text-[11px] font-medium text-indigo-400 bg-indigo-500/10 px-2.5 py-1 rounded-lg w-fit">
          <Sparkles className="w-3 h-3" />
          <span>{thought.recommendation_reason || thought.relevance_reason}</span>
        </div>
      )}

      {/* Header */}
      <div className="flex items-start justify-between gap-3">
        <Link to={`/profile/${thought.author_id}`} className="flex items-center gap-3 min-w-0">
          <div
            className="w-10 h-10 rounded-full bg-gradient-to-br from-violet-600 to-indigo-600 flex items-center justify-center text-white font-bold text-sm shrink-0 ring-2"
            style={{ '--tw-ring-color': thought.author?.aura_color || '#6366f1' }}
          >
            {thought.author?.display_name?.[0]?.toUpperCase() || 'V'}
          </div>
          <div className="min-w-0">
            <div className="flex items-center gap-2 flex-wrap">
              <span className="font-semibold text-sm truncate">
                {thought.author?.display_name || 'Viber'}
              </span>
              <AuraBadge level={thought.author?.aura_level || 1} color={thought.author?.aura_color || '#6366f1'} />
            </div>
            <p className="text-xs text-slate-400">
              @{thought.author?.username || 'viber'} • {new Date(thought.created_at).toLocaleDateString()}
              {thought.tribe && <span className="text-violet-400"> • in {thought.tribe.name}</span>}
            </p>
          </div>
        </Link>

        <div className="flex items-center gap-1.5 shrink-0">
          <span
            className={`px-2.5 py-0.5 rounded-full text-[11px] font-medium border ${
              EMOTION_BADGE_STYLES[thought.emotion_tag] || EMOTION_BADGE_STYLES.Curiosity
            }`}
          >
            {thought.emotion_tag}
          </span>
          {thought.sentiment_label && (
            <span
              className="px-2 py-0.5 rounded-full text-[10px] bg-slate-200/70 dark:bg-vibe-surface text-slate-500 dark:text-slate-400"
              title="AI Sentiment Estimate (not a factual claim about emotional state)"
            >
              AI Est: {thought.sentiment_label}
            </span>
          )}
        </div>
      </div>

      {/* Content */}
      <div className="space-y-2">
        {thought.title && <h3 className="font-display font-bold text-base">{thought.title}</h3>}
        <p className="text-sm text-slate-700 dark:text-slate-200 whitespace-pre-wrap leading-relaxed">
          {thought.caption}
        </p>
        {thought.hashtags?.length > 0 && (
          <div className="flex flex-wrap gap-1.5 pt-1">
            {thought.hashtags.map((tag) => (
              <Link
                key={tag}
                to={`/search?q=${encodeURIComponent('#' + tag)}&tab=posts`}
                className="text-xs text-indigo-400 hover:underline"
              >
                #{tag}
              </Link>
            ))}
          </div>
        )}
      </div>

      {/* Media */}
      {thought.media?.length > 0 && (
        <div className="rounded-xl overflow-hidden border border-slate-200 dark:border-vibe-border">
          <img src={thought.media[0].media_url} alt="Thought attachment" className="w-full max-h-96 object-cover" />
        </div>
      )}

      {/* Echoes (Reactions) */}
      <div className="flex flex-wrap items-center gap-1.5 pt-1">
        {ECHO_TYPES.map((echo) => {
          const Icon = echo.icon;
          const active = userEchoes.includes(echo.key);
          const count = echoCounts[echo.key] || 0;
          return (
            <button
              key={echo.key}
              onClick={() => handleToggleEcho(echo.key)}
              className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-xl text-xs font-medium border transition ${
                active
                  ? 'bg-indigo-500/20 border-indigo-500/50 text-indigo-300'
                  : 'bg-slate-100/70 dark:bg-vibe-surface/70 border-transparent text-slate-500 dark:text-slate-400 hover:border-slate-300 dark:hover:border-vibe-border'
              }`}
            >
              <Icon className={`w-3.5 h-3.5 ${active ? echo.color : ''}`} />
              <span>{count > 0 ? count : echo.label}</span>
            </button>
          );
        })}
      </div>

      {/* Action Bar */}
      <div className="flex items-center justify-between pt-2 border-t border-slate-200/70 dark:border-vibe-border/70 text-xs text-slate-400">
        <div className="flex items-center gap-4">
          <button onClick={loadComments} className="inline-flex items-center gap-1.5 hover:text-indigo-400 transition">
            <MessageCircle className="w-4 h-4" />
            <span>{revCount} Reverberations</span>
          </button>
          <button onClick={() => setEvolveOpen(true)} className="inline-flex items-center gap-1.5 hover:text-violet-400 transition">
            <GitBranch className="w-4 h-4" />
            <span>Evolve ({thought.evolution_count || 0})</span>
          </button>
          <button
            onClick={handleAiEvolvePreview}
            disabled={aiEvolving}
            className="inline-flex items-center gap-1 hover:text-cyan-400 transition"
            title="Get AI Thought Evolution idea"
          >
            <Wand2 className="w-3.5 h-3.5" />
            <span className="hidden sm:inline">{aiEvolving ? 'Thinking...' : 'AI Evolve'}</span>
          </button>
        </div>

        <div className="flex items-center gap-3">
          <button onClick={handleShare} className="hover:text-indigo-400 transition" title="Share">
            <Share2 className="w-4 h-4" />
          </button>
          {isOwner ? (
            <button onClick={handleDeletePost} className="hover:text-rose-400 transition" title="Delete Thought">
              <Trash2 className="w-4 h-4" />
            </button>
          ) : (
            <button onClick={handleReport} className="hover:text-amber-400 transition" title="Report Thought">
              <Flag className="w-4 h-4" />
            </button>
          )}
        </div>
      </div>

      {/* Reverberations (Comments) Drawer */}
      {showComments && (
        <div className="pt-3 border-t border-slate-200/70 dark:border-vibe-border/70 space-y-3">
          <form onSubmit={handleAddComment} className="flex gap-2">
            <input
              type="text"
              value={commentText}
              onChange={(e) => setCommentText(e.target.value)}
              placeholder={replyTo ? `Replying to @${replyTo.author?.username}...` : 'Add a Reverberation...'}
              className="vibe-input py-2 text-xs"
            />
            <button
              type="button"
              onClick={handleSmartReplies}
              disabled={smartReplyLoading}
              className="px-2.5 py-2 rounded-xl text-xs bg-violet-500/15 text-violet-400 border border-violet-500/30 hover:bg-violet-500/25 shrink-0 inline-flex items-center gap-1"
              title="Generate 3 Smart Reply suggestions"
            >
              <Sparkles className="w-3.5 h-3.5" />
              <span className="hidden sm:inline">{smartReplyLoading ? '...' : 'Smart Reply'}</span>
            </button>
            <button type="submit" className="vibe-btn-primary py-2 px-3">
              <Send className="w-3.5 h-3.5" />
            </button>
          </form>

          {smartReplies.length > 0 && (
            <div className="flex flex-wrap gap-1.5">
              {smartReplies.map((sug, idx) => (
                <button
                  key={idx}
                  type="button"
                  onClick={() => {
                    setCommentText(sug);
                    setSmartReplies([]);
                  }}
                  className="text-left text-[11px] px-2.5 py-1 rounded-xl bg-violet-500/10 text-violet-300 border border-violet-500/25 hover:bg-violet-500/20 transition"
                >
                  {sug}
                </button>
              ))}
            </div>
          )}

          {loadingComments ? (
            <p className="text-xs text-slate-400">Loading Reverberations...</p>
          ) : comments.length === 0 ? (
            <p className="text-xs text-slate-400">No Reverberations yet. Start the conversation!</p>
          ) : (
            <div className="space-y-2 max-h-64 overflow-y-auto pr-1">
              {comments.map((c) => (
                <div
                  key={c.id}
                  className={`p-2.5 rounded-xl bg-slate-100/80 dark:bg-vibe-surface/80 text-xs ${
                    c.parent_comment_id ? 'ml-6 border-l-2 border-indigo-500/40' : ''
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span className="font-semibold">@{c.author?.username || 'viber'}</span>
                    <div className="flex items-center gap-2 text-[11px] text-slate-400">
                      <span>{new Date(c.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
                      <button onClick={() => setReplyTo(c)} className="hover:text-indigo-400">
                        Reply
                      </button>
                      {c.author_id === viber?.id && (
                        <button onClick={() => handleDeleteComment(c.id)} className="hover:text-rose-400">
                          Delete
                        </button>
                      )}
                    </div>
                  </div>
                  <p className="mt-1 text-slate-700 dark:text-slate-300">{c.content}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {evolveOpen && (
        <ThoughtComposerModal
          parentPost={thought}
          onClose={() => setEvolveOpen(false)}
          onCreated={(newThought) => {
            setEvolveOpen(false);
            if (onEvolved) onEvolved(newThought);
          }}
        />
      )}
    </article>
  );
}
