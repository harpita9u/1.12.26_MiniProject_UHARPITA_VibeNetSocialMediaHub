import { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { supabase, isSupabaseConfigured } from '../services/supabaseClient';
import api from '../services/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [session, setSession] = useState(null);
  const [viber, setViber] = useState(null);
  const [loading, setLoading] = useState(true);

  const fetchViberProfile = useCallback(async () => {
    try {
      const { data } = await api.get('/auth/me');
      setViber(data.viber);
    } catch {
      setViber(null);
    }
  }, []);

  useEffect(() => {
    if (!isSupabaseConfigured || !supabase) {
      setLoading(false);
      return;
    }

    supabase.auth.getSession().then(({ data }) => {
      setSession(data.session);
      if (data.session) {
        fetchViberProfile().finally(() => setLoading(false));
      } else {
        setLoading(false);
      }
    });

    const { data: listener } = supabase.auth.onAuthStateChange((_event, newSession) => {
      setSession(newSession);
      if (newSession) {
        fetchViberProfile();
      } else {
        setViber(null);
      }
    });

    return () => listener.subscription.unsubscribe();
  }, [fetchViberProfile]);

  const signUp = async ({ email, password, username, displayName }) => {
    if (!supabase) throw new Error('Supabase is not configured in frontend/.env');
    const { data, error } = await supabase.auth.signUp({
      email,
      password,
      options: {
        data: { username, display_name: displayName || username },
      },
    });
    if (error) throw error;
    return data;
  };

  const signIn = async ({ email, password }) => {
    if (!supabase) throw new Error('Supabase is not configured in frontend/.env');
    const { data, error } = await supabase.auth.signInWithPassword({ email, password });
    if (error) throw error;
    return data;
  };

  const signOut = async () => {
    if (!supabase) return;
    await supabase.auth.signOut();
    setSession(null);
    setViber(null);
  };

  const resetPassword = async (email) => {
    if (!supabase) throw new Error('Supabase is not configured in frontend/.env');
    const { error } = await supabase.auth.resetPasswordForEmail(email, {
      redirectTo: `${window.location.origin}/settings`,
    });
    if (error) throw error;
  };

  return (
    <AuthContext.Provider
      value={{
        session,
        user: session?.user || null,
        viber,
        loading,
        isAuthenticated: Boolean(session?.user),
        isSupabaseConfigured,
        signUp,
        signIn,
        signOut,
        resetPassword,
        refreshViber: fetchViberProfile,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within AuthProvider');
  return ctx;
}
