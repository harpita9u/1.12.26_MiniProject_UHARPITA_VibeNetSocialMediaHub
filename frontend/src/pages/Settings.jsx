import { useEffect, useState } from 'react';
import { Settings as SettingsIcon, Save, Sun, Moon } from 'lucide-react';
import AppShell from '../components/layout/AppShell';
import api from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import { useTheme } from '../contexts/ThemeContext';
import { useToast } from '../contexts/ToastContext';

export default function Settings() {
  const { viber, refreshViber } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const { showToast } = useToast();

  const [displayName, setDisplayName] = useState('');
  const [username, setUsername] = useState('');
  const [bio, setBio] = useState('');
  const [location, setLocation] = useState('');
  const [interests, setInterests] = useState('');
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (viber) {
      setDisplayName(viber.display_name || '');
      setUsername(viber.username || '');
      setBio(viber.bio || '');
      setLocation(viber.location || '');
      setInterests((viber.interests || []).join(', '));
    }
  }, [viber]);

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      const interestList = interests
        .split(',')
        .map((i) => i.trim().toLowerCase())
        .filter(Boolean);

      await api.put('/profiles/me', {
        display_name: displayName.trim(),
        username: username.trim(),
        bio: bio.trim(),
        location: location.trim(),
        interests: interestList,
      });
      await refreshViber();
      showToast('Profile & VibeMatch interests saved!', 'success');
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setSaving(false);
    }
  };

  return (
    <AppShell>
      <div className="space-y-5">
        <div className="glass-card p-5 flex items-center justify-between">
          <div>
            <h1 className="font-display font-bold text-xl flex items-center gap-2">
              <SettingsIcon className="w-5 h-5 text-indigo-400" />
              Profile & Universe Settings
            </h1>
            <p className="text-xs text-slate-400">Customize your Viber identity, interests, and appearance.</p>
          </div>
          <button
            onClick={toggleTheme}
            className="inline-flex items-center gap-2 px-3.5 py-2 rounded-xl text-xs font-semibold bg-slate-100 dark:bg-vibe-surface border border-slate-200 dark:border-vibe-border"
          >
            {theme === 'dark' ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4 text-indigo-500" />}
            {theme === 'dark' ? 'Switch to Light' : 'Switch to Dark'}
          </button>
        </div>

        <form onSubmit={handleSave} className="glass-card p-6 space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-medium text-slate-400 mb-1">Display Name</label>
              <input
                type="text"
                required
                value={displayName}
                onChange={(e) => setDisplayName(e.target.value)}
                className="vibe-input"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-400 mb-1">Username</label>
              <input
                type="text"
                required
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                className="vibe-input"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-400 mb-1">Bio</label>
            <textarea
              rows={3}
              value={bio}
              onChange={(e) => setBio(e.target.value)}
              placeholder="Tell other Vibers about your vibe..."
              className="vibe-input"
            />
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-400 mb-1">Location (optional)</label>
            <input
              type="text"
              value={location}
              onChange={(e) => setLocation(e.target.value)}
              placeholder="e.g. Bengaluru, IN"
              className="vibe-input"
            />
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-400 mb-1">
              Interests (comma separated — powers Personalized Feed & VibeMatch)
            </label>
            <input
              type="text"
              value={interests}
              onChange={(e) => setInterests(e.target.value)}
              placeholder="e.g. python, machine learning, react, ui design"
              className="vibe-input"
            />
          </div>

          <button type="submit" disabled={saving} className="vibe-btn-primary text-sm">
            <Save className="w-4 h-4" />
            {saving ? 'Saving...' : 'Save Changes'}
          </button>
        </form>
      </div>
    </AppShell>
  );
}
