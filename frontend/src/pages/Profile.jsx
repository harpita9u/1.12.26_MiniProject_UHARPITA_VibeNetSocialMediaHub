import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { MapPin, Calendar, Award, UserPlus, UserCheck, Settings } from 'lucide-react';
import AppShell from '../components/layout/AppShell';
import ThoughtCard from '../components/posts/ThoughtCard';
import AuraBadge from '../components/common/AuraBadge';
import api from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import { useToast } from '../contexts/ToastContext';

export default function Profile() {
  const { userId } = useParams();
  const { viber } = useAuth();
  const { showToast } = useToast();

  const targetId = userId || viber?.id;
  const isOwn = !userId || userId === viber?.id;

  const [profile, setProfile] = useState(null);
  const [thoughts, setThoughts] = useState([]);
  const [loading, setLoading] = useState(true);

  const loadProfile = useCallback(async () => {
    if (!targetId) return;
    setLoading(true);
    try {
      const { data } = await api.get(`/profiles/${targetId}`);
      setProfile(data.profile);
      setThoughts(data.thoughts || []);
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setLoading(false);
    }
  }, [targetId, showToast]);

  useEffect(() => {
    loadProfile();
  }, [loadProfile]);

  const handleToggleFollow = async () => {
    try {
      const { data } = await api.post(`/users/${targetId}/follow`);
      setProfile((prev) => ({
        ...prev,
        is_following: data.following,
        followers_count: prev.followers_count + (data.following ? 1 : -1),
      }));
      showToast(data.following ? 'Soul Link formed!' : 'Soul Link removed.', 'success');
    } catch (err) {
      showToast(err.message, 'error');
    }
  };

  return (
    <AppShell>
      {loading ? (
        <div className="glass-card p-8 text-center text-sm text-slate-400">Loading Viber profile...</div>
      ) : !profile ? (
        <div className="glass-card p-8 text-center text-sm text-slate-400">Viber not found.</div>
      ) : (
        <div className="space-y-5">
          <div className="glass-card p-6 space-y-4">
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div className="flex items-center gap-4">
                <div
                  className="w-16 h-16 rounded-2xl bg-gradient-to-br from-violet-600 to-cyan-500 flex items-center justify-center text-white font-display font-bold text-2xl ring-4"
                  style={{ '--tw-ring-color': profile.aura_color || '#6366f1' }}
                >
                  {profile.display_name?.[0]?.toUpperCase() || 'V'}
                </div>
                <div>
                  <div className="flex items-center gap-2 flex-wrap">
                    <h1 className="font-display font-bold text-2xl">{profile.display_name}</h1>
                    <AuraBadge
                      level={profile.aura_level}
                      color={profile.aura_color}
                      points={profile.aura_points}
                      tierName={profile.aura_tier_name}
                    />
                  </div>
                  <p className="text-sm text-slate-400">@{profile.username}</p>
                </div>
              </div>

              {isOwn ? (
                <Link
                  to="/settings"
                  className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-semibold bg-slate-100 dark:bg-vibe-surface border border-slate-200 dark:border-vibe-border hover:border-indigo-500/50 transition"
                >
                  <Settings className="w-4 h-4" /> Edit Profile
                </Link>
              ) : (
                <button onClick={handleToggleFollow} className="vibe-btn-primary text-xs">
                  {profile.is_following ? (
                    <>
                      <UserCheck className="w-4 h-4" /> Soul Linked
                    </>
                  ) : (
                    <>
                      <UserPlus className="w-4 h-4" /> Form Soul Link
                    </>
                  )}
                </button>
              )}
            </div>

            {profile.bio && <p className="text-sm text-slate-700 dark:text-slate-200">{profile.bio}</p>}

            <div className="flex flex-wrap gap-4 text-xs text-slate-400">
              {profile.location && (
                <span className="flex items-center gap-1">
                  <MapPin className="w-3.5 h-3.5" /> {profile.location}
                </span>
              )}
              <span className="flex items-center gap-1">
                <Calendar className="w-3.5 h-3.5" /> Joined {new Date(profile.created_at).toLocaleDateString()}
              </span>
              <span>
                <strong className="text-slate-200">{profile.followers_count}</strong> Followers
              </span>
              <span>
                <strong className="text-slate-200">{profile.following_count}</strong> Following
              </span>
            </div>

            {profile.interests?.length > 0 && (
              <div className="flex flex-wrap gap-1.5">
                {profile.interests.map((intr) => (
                  <span
                    key={intr}
                    className="px-2.5 py-1 rounded-xl text-xs bg-indigo-500/15 text-indigo-400 border border-indigo-500/20"
                  >
                    #{intr}
                  </span>
                ))}
              </div>
            )}

            {profile.badges?.length > 0 && (
              <div className="pt-3 border-t border-slate-200/70 dark:border-vibe-border/70">
                <p className="text-xs font-semibold text-slate-400 mb-2 flex items-center gap-1.5">
                  <Award className="w-4 h-4 text-amber-400" /> Earned Badges
                </p>
                <div className="flex flex-wrap gap-2">
                  {profile.badges.map((b) => (
                    <span
                      key={b.id}
                      className="px-3 py-1.5 rounded-xl text-xs font-medium bg-amber-500/10 text-amber-300 border border-amber-500/25"
                      title={b.description}
                    >
                      {b.name}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>

          <div className="space-y-4">
            <h2 className="font-display font-semibold text-base px-1">Published Thoughts ({thoughts.length})</h2>
            {thoughts.length === 0 ? (
              <div className="glass-card p-8 text-center text-sm text-slate-400">No Thoughts published yet.</div>
            ) : (
              thoughts.map((t) => (
                <ThoughtCard
                  key={t.id}
                  thought={t}
                  onDeleted={(id) => setThoughts((prev) => prev.filter((item) => item.id !== id))}
                />
              ))
            )}
          </div>
        </div>
      )}
    </AppShell>
  );
}
