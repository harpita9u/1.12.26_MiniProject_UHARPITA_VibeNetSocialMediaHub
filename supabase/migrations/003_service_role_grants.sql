-- VibeNet Social Media Hub - Least-Privilege Grants for service_role
-- Generated from Flask backend audit (routes, services, and middleware).
-- Does NOT modify RLS policies and does NOT grant extra privileges to anon or authenticated.

-- 1. Allow service_role to resolve objects in the public schema
GRANT USAGE ON SCHEMA public TO service_role;

-- 2. Table privileges mapped strictly to Flask backend operations
GRANT SELECT, INSERT, UPDATE ON public.profiles TO service_role;
GRANT SELECT, INSERT, DELETE ON public.user_interests TO service_role;

GRANT SELECT, INSERT, UPDATE ON public.tribes TO service_role;
GRANT SELECT, INSERT, DELETE ON public.tribe_members TO service_role;

GRANT SELECT, INSERT, UPDATE, DELETE ON public.posts TO service_role;
GRANT SELECT, INSERT ON public.post_media TO service_role;
GRANT SELECT, INSERT, UPDATE ON public.hashtags TO service_role;
GRANT SELECT, INSERT ON public.post_hashtags TO service_role;

GRANT SELECT, INSERT, UPDATE, DELETE ON public.comments TO service_role;
GRANT SELECT, INSERT, DELETE ON public.reactions TO service_role;

GRANT SELECT, INSERT, DELETE ON public.follows TO service_role;
GRANT SELECT, INSERT, UPDATE ON public.direct_messages TO service_role;

GRANT SELECT, INSERT ON public.aura_transactions TO service_role;
GRANT SELECT ON public.badges TO service_role;
GRANT SELECT, INSERT ON public.user_badges TO service_role;

GRANT SELECT, INSERT, UPDATE ON public.notifications TO service_role;

GRANT SELECT, INSERT ON public.reports TO service_role;
GRANT SELECT, INSERT ON public.moderation_audit_logs TO service_role;

GRANT SELECT, INSERT, UPDATE ON public.post_embeddings TO service_role;
GRANT SELECT, INSERT, DELETE ON public.search_history TO service_role;
GRANT INSERT ON public.ai_interaction_logs TO service_role;

-- 3. Function / RPC execution for Smart AI Search (matches 002_rls_and_functions.sql)
GRANT EXECUTE ON FUNCTION public.match_posts(vector, double precision, integer) TO service_role;

-- 4. Sequences (read-only usage/select)
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO service_role;
