import { useEffect, useState } from 'react';
import { useLocation } from 'react-router-dom';
import { MessageSquare, Send, Sparkles, MessageCircleHeart } from 'lucide-react';
import AppShell from '../components/layout/AppShell';
import api from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import { useToast } from '../contexts/ToastContext';

export default function Messages() {
  const { viber } = useAuth();
  const { showToast } = useToast();
  const location = useLocation();
  const [threads, setThreads] = useState([]);
  const [contacts, setContacts] = useState([]);
  const [activePeer, setActivePeer] = useState(null);
  const [messages, setMessages] = useState([]);
  const [text, setText] = useState(location.state?.prefill || '');
  const [suggestions, setSuggestions] = useState([]);
  const [aiLoading, setAiLoading] = useState(false);

  useEffect(() => {
    async function load() {
      try {
        const [tRes, cRes] = await Promise.all([
          api.get('/messages'),
          viber?.id ? api.get(`/users/${viber.id}/connections`) : Promise.resolve({ data: { following: [] } }),
        ]);
        setThreads(tRes.data.threads || []);
        setContacts(cRes.data.following || []);
      } catch (err) {
        showToast(err.message, 'error');
      }
    }
    load();
  }, [viber?.id, showToast]);

  const openThread = async (peer) => {
    setActivePeer(peer);
    setSuggestions([]);
    try {
      const { data } = await api.get(`/messages/${peer.id}`);
      setMessages(data.messages || []);
    } catch (err) {
      showToast(err.message, 'error');
    }
  };

  const handleSend = async (e) => {
    e.preventDefault();
    if (!text.trim() || !activePeer) return;
    try {
      const { data } = await api.post(`/messages/${activePeer.id}`, { content: text.trim() });
      setMessages((prev) => [...prev, data.message]);
      setText('');
      setSuggestions([]);
    } catch (err) {
      showToast(err.message, 'error');
    }
  };

  const handleSmartReplies = async () => {
    if (!activePeer) return;
    const latest = [...messages].reverse().find((m) => m.sender_id === activePeer.id) || messages[messages.length - 1];
    if (!latest) {
      showToast('No messages in this thread yet — try Icebreakers instead!', 'info');
      return;
    }
    setAiLoading(true);
    try {
      const { data } = await api.post('/ai/companion/smart-replies', {
        target_text: latest.content,
        context_type: 'dm',
      });
      setSuggestions(data.suggestions || []);
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setAiLoading(false);
    }
  };

  const handleIcebreakers = async () => {
    if (!activePeer) return;
    setAiLoading(true);
    try {
      const { data } = await api.post('/ai/companion/icebreakers', {
        target_user_id: activePeer.id,
      });
      setSuggestions(data.icebreakers || []);
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setAiLoading(false);
    }
  };

  return (
    <AppShell>
      <div className="glass-card overflow-hidden grid grid-cols-1 md:grid-cols-3 min-h-[540px]">
        <div className="border-r border-slate-200/80 dark:border-vibe-border/80 p-4 space-y-4">
          <h1 className="font-display font-bold text-lg flex items-center gap-2">
            <MessageSquare className="w-5 h-5 text-indigo-400" />
            Messages
          </h1>

          {threads.length > 0 && (
            <div className="space-y-1">
              <p className="text-[11px] text-slate-400 uppercase tracking-wider">Recent</p>
              {threads.map((t) => (
                <button
                  key={t.peer.id}
                  onClick={() => openThread(t.peer)}
                  className={`w-full text-left p-2.5 rounded-xl transition ${
                    activePeer?.id === t.peer.id
                      ? 'bg-indigo-600/20 border border-indigo-500/40'
                      : 'hover:bg-slate-100 dark:hover:bg-vibe-surface'
                  }`}
                >
                  <p className="text-sm font-semibold truncate">{t.peer.display_name || 'Viber'}</p>
                  <p className="text-xs text-slate-400 truncate">{t.last_message?.content}</p>
                </button>
              ))}
            </div>
          )}

          <div className="space-y-1">
            <p className="text-[11px] text-slate-400 uppercase tracking-wider">Soul Links</p>
            {contacts.length === 0 ? (
              <p className="text-xs text-slate-400">Follow Vibers in Soul Links to message them.</p>
            ) : (
              contacts.map((c) => (
                <button
                  key={c.id}
                  onClick={() => openThread(c)}
                  className="w-full text-left p-2 rounded-xl text-xs hover:bg-slate-100 dark:hover:bg-vibe-surface"
                >
                  {c.display_name} (@{c.username})
                </button>
              ))
            )}
          </div>
        </div>

        <div className="md:col-span-2 flex flex-col justify-between p-4">
          {!activePeer ? (
            <div className="flex-1 flex items-center justify-center text-sm text-slate-400">
              Select a Soul Link to start messaging.
            </div>
          ) : (
            <>
              <div className="pb-3 border-b border-slate-200/70 dark:border-vibe-border/70">
                <p className="font-semibold text-sm">{activePeer.display_name}</p>
                <p className="text-xs text-slate-400">@{activePeer.username}</p>
              </div>
              <div className="flex-1 py-4 space-y-2 overflow-y-auto max-h-96">
                {messages.map((m) => {
                  const mine = m.sender_id === viber?.id;
                  return (
                    <div key={m.id} className={`flex ${mine ? 'justify-end' : 'justify-start'}`}>
                      <div
                        className={`max-w-xs px-3.5 py-2 rounded-2xl text-xs ${
                          mine
                            ? 'bg-indigo-600 text-white'
                            : 'bg-slate-100 dark:bg-vibe-surface text-slate-800 dark:text-slate-200'
                        }`}
                      >
                        {m.content}
                      </div>
                    </div>
                  );
                })}
              </div>
              {suggestions.length > 0 && (
                <div className="flex flex-wrap gap-1.5 pb-2">
                  {suggestions.map((sug, idx) => (
                    <button
                      key={idx}
                      type="button"
                      onClick={() => {
                        setText(sug);
                        setSuggestions([]);
                      }}
                      className="text-left text-[11px] px-2.5 py-1.5 rounded-xl bg-violet-500/15 text-violet-300 border border-violet-500/25 hover:bg-violet-500/25 transition"
                    >
                      {sug}
                    </button>
                  ))}
                </div>
              )}

              <div className="flex items-center gap-2 pb-2">
                <button
                  type="button"
                  onClick={handleSmartReplies}
                  disabled={aiLoading}
                  className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-[11px] font-medium bg-violet-500/15 text-violet-400 border border-violet-500/25 hover:bg-violet-500/25"
                >
                  <Sparkles className="w-3 h-3" /> {aiLoading ? '...' : 'Smart Reply'}
                </button>
                <button
                  type="button"
                  onClick={handleIcebreakers}
                  disabled={aiLoading}
                  className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-[11px] font-medium bg-indigo-500/15 text-indigo-400 border border-indigo-500/25 hover:bg-indigo-500/25"
                >
                  <MessageCircleHeart className="w-3 h-3" /> Icebreakers
                </button>
              </div>

              <form onSubmit={handleSend} className="flex gap-2 pt-3 border-t border-slate-200/70 dark:border-vibe-border/70">
                <input
                  type="text"
                  value={text}
                  onChange={(e) => setText(e.target.value)}
                  placeholder="Write a message..."
                  className="vibe-input py-2 text-xs"
                />
                <button type="submit" className="vibe-btn-primary py-2 px-3">
                  <Send className="w-4 h-4" />
                </button>
              </form>
            </>
          )}
        </div>
      </div>
    </AppShell>
  );
}
