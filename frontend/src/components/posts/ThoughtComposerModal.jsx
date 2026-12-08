import { useEffect, useState } from 'react';
import { X, Sparkles, Image as ImageIcon, Wand2, Copy, RefreshCw, ArrowDownToLine, Hash } from 'lucide-react';
import api from '../../services/api';
import { useToast } from '../../contexts/ToastContext';

const EMOTIONS = ['Joy', 'Curiosity', 'Nostalgia', 'Rage'];
const TONES = ['Professional', 'Casual', 'Creative', 'Funny', 'Inspirational', 'Informative'];

export default function ThoughtComposerModal({ onClose, onCreated, parentPost = null, defaultTribeId = '' }) {
  const { showToast } = useToast();

  const [title, setTitle] = useState('');
  const [caption, setCaption] = useState('');
  const [emotionTag, setEmotionTag] = useState('Curiosity');
  const [tribeId, setTribeId] = useState(defaultTribeId);
  const [hashtags, setHashtags] = useState('');
  const [imageUrl, setImageUrl] = useState('');
  const [uploading, setUploading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [tribes, setTribes] = useState([]);

  // AI Post Generator state
  const [showAiPanel, setShowAiPanel] = useState(false);
  const [aiIdea, setAiIdea] = useState('');
  const [aiTone, setAiTone] = useState('Creative');
  const [aiProvider, setAiProvider] = useState('gemini');
  const [aiLoading, setAiLoading] = useState(false);
  const [aiPreview, setAiPreview] = useState(null);

  useEffect(() => {
    api.get('/tribes').then(({ data }) => setTribes(data.tribes || [])).catch(() => {});
  }, []);

  const handleImageUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    try {
      const formData = new FormData();
      formData.append('file', file);
      const { data } = await api.post('/posts/upload-image', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setImageUrl(data.url);
      showToast('Image uploaded successfully!', 'success');
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setUploading(false);
    }
  };

  const handleAiGenerate = async () => {
    if (!aiIdea.trim()) {
      showToast('Enter an idea or draft for the AI Post Generator.', 'error');
      return;
    }
    setAiLoading(true);
    try {
      const { data } = await api.post(
        '/ai/generate-post',
        {
          idea: aiIdea,
          tone: aiTone,
          provider: aiProvider,
        },
        { timeout: 60000 }
      );
      setAiPreview(data.generated);
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setAiLoading(false);
    }
  };

  const handleSuggestHashtags = async () => {
    const sourceText = caption.trim() || aiIdea.trim();
    if (!sourceText) {
      showToast('Write a Thought or idea first so AI can suggest hashtags.', 'info');
      return;
    }
    setAiLoading(true);
    try {
      const { data } = await api.post('/ai/suggest-hashtags', { text: sourceText });
      const suggested = (data.hashtags || []).join(', ');
      setHashtags(suggested);
      showToast('Hashtags suggested!', 'success');
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setAiLoading(false);
    }
  };

  const insertAiPreview = () => {
    if (!aiPreview) return;
    if (aiPreview.title) setTitle(aiPreview.title);
    if (aiPreview.caption) setCaption(aiPreview.caption);
    if (aiPreview.emotion_tag && EMOTIONS.includes(aiPreview.emotion_tag)) {
      setEmotionTag(aiPreview.emotion_tag);
    }
    if (Array.isArray(aiPreview.hashtags) && aiPreview.hashtags.length > 0) {
      setHashtags(aiPreview.hashtags.join(', '));
    }
    setShowAiPanel(false);
    showToast('AI draft inserted! Review and edit before publishing.', 'success');
  };

  const copyAiPreview = () => {
    if (!aiPreview) return;
    navigator.clipboard.writeText(`${aiPreview.title ? aiPreview.title + '\n\n' : ''}${aiPreview.caption}`);
    showToast('Copied AI draft to clipboard', 'success');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!caption.trim()) {
      showToast('Your Thought cannot be empty.', 'error');
      return;
    }
    setSubmitting(true);
    try {
      const tagList = hashtags
        .split(',')
        .map((t) => t.trim().replace(/^#/, ''))
        .filter(Boolean);
      const { data } = await api.post('/posts', {
        title: title.trim(),
        caption: caption.trim(),
        emotion_tag: emotionTag,
        tribe_id: tribeId || null,
        parent_post_id: parentPost?.id || null,
        image_url: imageUrl,
        hashtags: tagList,
      });
      if (data.moderation?.status === 'flagged') {
        showToast('Your Thought was flagged for moderator review before appearing publicly.', 'info');
      } else {
        showToast('Thought published! +15 Aura earned.', 'success');
      }
      if (onCreated) onCreated(data.thought);
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4 overflow-y-auto">
      <div className="glass-card w-full max-w-2xl p-6 space-y-4 my-8">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="font-display font-bold text-lg">
              {parentPost ? 'Evolve Thought' : 'Create a New Thought'}
            </h2>
            {parentPost && (
              <p className="text-xs text-slate-400">
                Derivative of: &ldquo;{parentPost.title || parentPost.caption.slice(0, 60)}&rdquo;
              </p>
            )}
          </div>
          <button onClick={onClose} className="p-2 rounded-xl hover:bg-slate-200/60 dark:hover:bg-vibe-surface">
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Toggle AI Post Generator */}
        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => setShowAiPanel(!showAiPanel)}
            className="inline-flex items-center gap-2 px-3 py-1.5 rounded-xl text-xs font-semibold bg-violet-500/15 text-violet-400 border border-violet-500/30 hover:bg-violet-500/25 transition"
          >
            <Wand2 className="w-3.5 h-3.5" />
            {showAiPanel ? 'Hide AI Post Generator' : 'AI Post Generator'}
          </button>
          <button
            type="button"
            onClick={handleSuggestHashtags}
            disabled={aiLoading}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-medium bg-cyan-500/15 text-cyan-400 border border-cyan-500/30 hover:bg-cyan-500/25 transition"
          >
            <Hash className="w-3.5 h-3.5" />
            Suggest Hashtags
          </button>
        </div>

        {/* AI Post Generator Panel */}
        {showAiPanel && (
          <div className="p-4 rounded-xl bg-slate-100/80 dark:bg-vibe-surface/90 border border-violet-500/30 space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-violet-400 flex items-center gap-1.5">
                <Sparkles className="w-3.5 h-3.5" />
                AI Writing Assistant
              </span>
              <select
                value={aiProvider}
                onChange={(e) => setAiProvider(e.target.value)}
                className="text-xs rounded-lg px-2 py-1 bg-white dark:bg-vibe-card border border-slate-200 dark:border-vibe-border"
              >
                <option value="gemini">Gemini (with Groq fallback)</option>
                <option value="groq">Groq (with Gemini fallback)</option>
              </select>
            </div>

            <textarea
              rows={2}
              value={aiIdea}
              onChange={(e) => setAiIdea(e.target.value)}
              placeholder='e.g. "I completed my first machine learning project."'
              className="vibe-input text-xs"
            />

            <div className="flex flex-wrap items-center gap-2">
              <span className="text-xs text-slate-400">Tone:</span>
              {TONES.map((t) => (
                <button
                  key={t}
                  type="button"
                  onClick={() => setAiTone(t)}
                  className={`px-2.5 py-1 rounded-lg text-xs font-medium transition ${
                    aiTone === t
                      ? 'bg-indigo-600 text-white'
                      : 'bg-white dark:bg-vibe-card text-slate-500 dark:text-slate-300 border border-slate-200 dark:border-vibe-border'
                  }`}
                >
                  {t}
                </button>
              ))}
            </div>

            <button
              type="button"
              onClick={handleAiGenerate}
              disabled={aiLoading}
              className="vibe-btn-primary text-xs py-2"
            >
              {aiLoading ? 'Generating...' : aiPreview ? 'Regenerate' : 'Generate Thought'}
            </button>

            {aiPreview && (
              <div className="p-3 rounded-xl bg-white dark:bg-vibe-card border border-slate-200 dark:border-vibe-border space-y-2">
                {aiPreview.title && <p className="text-sm font-semibold">{aiPreview.title}</p>}
                <p className="text-xs text-slate-600 dark:text-slate-300 whitespace-pre-wrap">{aiPreview.caption}</p>
                {Array.isArray(aiPreview.hashtags) && aiPreview.hashtags.length > 0 && (
                  <p className="text-xs text-indigo-400">
                    {aiPreview.hashtags.map((h) => `#${h}`).join(' ')}
                  </p>
                )}
                <div className="flex flex-wrap gap-2 pt-1">
                  <button type="button" onClick={insertAiPreview} className="vibe-btn-primary text-xs py-1.5 px-3">
                    <ArrowDownToLine className="w-3.5 h-3.5" />
                    Insert into Thought Editor
                  </button>
                  <button
                    type="button"
                    onClick={handleAiGenerate}
                    disabled={aiLoading}
                    className="inline-flex items-center gap-1 px-3 py-1.5 rounded-xl text-xs bg-slate-200 dark:bg-vibe-surface"
                  >
                    <RefreshCw className="w-3.5 h-3.5" />
                    Regenerate
                  </button>
                  <button
                    type="button"
                    onClick={copyAiPreview}
                    className="inline-flex items-center gap-1 px-3 py-1.5 rounded-xl text-xs bg-slate-200 dark:bg-vibe-surface"
                  >
                    <Copy className="w-3.5 h-3.5" />
                    Copy
                  </button>
                </div>
              </div>
            )}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-3">
          <input
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Thought title (optional)"
            className="vibe-input font-medium"
          />

          <textarea
            rows={4}
            value={caption}
            onChange={(e) => setCaption(e.target.value)}
            placeholder="Share your Thought with the VibeNet universe..."
            className="vibe-input"
            required
          />

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-xs text-slate-400 mb-1">Emotion Tag</label>
              <div className="flex flex-wrap gap-1.5">
                {EMOTIONS.map((em) => (
                  <button
                    key={em}
                    type="button"
                    onClick={() => setEmotionTag(em)}
                    className={`px-3 py-1 rounded-xl text-xs font-medium transition ${
                      emotionTag === em
                        ? 'bg-indigo-600 text-white'
                        : 'bg-slate-100 dark:bg-vibe-surface text-slate-500 dark:text-slate-300'
                    }`}
                  >
                    {em}
                  </button>
                ))}
              </div>
            </div>

            <div>
              <label className="block text-xs text-slate-400 mb-1">Post to Tribe (optional)</label>
              <select
                value={tribeId}
                onChange={(e) => setTribeId(e.target.value)}
                className="vibe-input py-2 text-xs"
              >
                <option value="">Public Universe (No specific Tribe)</option>
                {tribes.map((tr) => (
                  <option key={tr.id} value={tr.id}>
                    {tr.name} ({tr.category})
                  </option>
                ))}
              </select>
            </div>
          </div>

          <input
            type="text"
            value={hashtags}
            onChange={(e) => setHashtags(e.target.value)}
            placeholder="Hashtags (comma separated, e.g. ai, python, webdev)"
            className="vibe-input text-xs"
          />

          {imageUrl && (
            <div className="relative rounded-xl overflow-hidden border border-vibe-border max-h-48">
              <img src={imageUrl} alt="Thought attachment" className="w-full h-48 object-cover" />
              <button
                type="button"
                onClick={() => setImageUrl('')}
                className="absolute top-2 right-2 p-1.5 rounded-full bg-black/70 text-white"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
          )}

          <div className="flex items-center justify-between pt-2">
            <label className="inline-flex items-center gap-2 px-3 py-2 rounded-xl text-xs font-medium bg-slate-100 dark:bg-vibe-surface hover:bg-slate-200 dark:hover:bg-vibe-border cursor-pointer transition">
              <ImageIcon className="w-4 h-4 text-indigo-400" />
              <span>{uploading ? 'Uploading...' : 'Attach Image'}</span>
              <input type="file" accept="image/*" onChange={handleImageUpload} className="hidden" disabled={uploading} />
            </label>

            <div className="flex items-center gap-2">
              <button type="button" onClick={onClose} className="px-4 py-2 rounded-xl text-sm text-slate-400 hover:text-slate-200">
                Cancel
              </button>
              <button type="submit" disabled={submitting} className="vibe-btn-primary text-sm">
                {submitting ? 'Publishing...' : 'Publish Thought'}
              </button>
            </div>
          </div>
        </form>
      </div>
    </div>
  );
}
