import { useEffect, useState } from 'react';
import { Bell, CheckCheck } from 'lucide-react';
import AppShell from '../components/layout/AppShell';
import api from '../services/api';
import { useToast } from '../contexts/ToastContext';

export default function Notifications() {
  const { showToast } = useToast();
  const [notifications, setNotifications] = useState([]);
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    try {
      const { data } = await api.get('/notifications');
      setNotifications(data.notifications || []);
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const markAllRead = async () => {
    try {
      await api.post('/notifications/read-all');
      setNotifications((prev) => prev.map((n) => ({ ...n, is_read: true })));
      showToast('All notifications marked as read', 'success');
    } catch (err) {
      showToast(err.message, 'error');
    }
  };

  return (
    <AppShell>
      <div className="space-y-4">
        <div className="glass-card p-5 flex items-center justify-between">
          <div>
            <h1 className="font-display font-bold text-xl flex items-center gap-2">
              <Bell className="w-5 h-5 text-indigo-400" />
              Notifications
            </h1>
            <p className="text-xs text-slate-400">Echoes, Reverberations, and Soul Link updates.</p>
          </div>
          <button onClick={markAllRead} className="inline-flex items-center gap-1.5 text-xs text-indigo-400 hover:underline">
            <CheckCheck className="w-4 h-4" /> Mark all read
          </button>
        </div>

        {loading ? (
          <div className="glass-card p-8 text-center text-sm text-slate-400">Loading notifications...</div>
        ) : notifications.length === 0 ? (
          <div className="glass-card p-8 text-center text-sm text-slate-400">You are all caught up!</div>
        ) : (
          <div className="space-y-2">
            {notifications.map((n) => (
              <div
                key={n.id}
                className={`glass-card p-4 flex items-center justify-between gap-3 ${
                  !n.is_read ? 'border-l-4 border-l-indigo-500' : 'opacity-80'
                }`}
              >
                <div>
                  <p className="text-sm">
                    <span className="font-semibold">@{n.actor?.username || 'someone'}</span> {n.message}
                  </p>
                  <p className="text-[11px] text-slate-400 mt-0.5">{new Date(n.created_at).toLocaleString()}</p>
                </div>
                {!n.is_read && <span className="w-2.5 h-2.5 rounded-full bg-indigo-500 shrink-0" />}
              </div>
            ))}
          </div>
        )}
      </div>
    </AppShell>
  );
}
