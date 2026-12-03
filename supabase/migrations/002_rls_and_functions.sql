-- VibeNet Social Media Hub - Row Level Security & Helper Functions

-- 1. Auto-update updated_at timestamp
CREATE OR REPLACE FUNCTION public.handle_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS set_profiles_updated_at ON public.profiles;
CREATE TRIGGER set_profiles_updated_at BEFORE UPDATE ON public.profiles FOR EACH ROW EXECUTE FUNCTION public.handle_updated_at();

DROP TRIGGER IF EXISTS set_posts_updated_at ON public.posts;
CREATE TRIGGER set_posts_updated_at BEFORE UPDATE ON public.posts FOR EACH ROW EXECUTE FUNCTION public.handle_updated_at();

DROP TRIGGER IF EXISTS set_comments_updated_at ON public.comments;
CREATE TRIGGER set_comments_updated_at BEFORE UPDATE ON public.comments FOR EACH ROW EXECUTE FUNCTION public.handle_updated_at();

DROP TRIGGER IF EXISTS set_tribes_updated_at ON public.tribes;
CREATE TRIGGER set_tribes_updated_at BEFORE UPDATE ON public.tribes FOR EACH ROW EXECUTE FUNCTION public.handle_updated_at();

-- 2. Auto-create profile when a new auth.user signs up
CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS TRIGGER AS $$
DECLARE
    base_username TEXT;
    final_username TEXT;
BEGIN
    base_username := COALESCE(
        NEW.raw_user_meta_data->>'username',
        SPLIT_PART(NEW.email, '@', 1)
    );
    base_username := LOWER(REGEXP_REPLACE(base_username, '[^a-zA-Z0-9_]', '', 'g'));
    IF LENGTH(base_username) < 3 THEN
        base_username := 'viber_' || SUBSTRING(NEW.id::TEXT, 1, 6);
    END IF;
    final_username := base_username;
    IF EXISTS (SELECT 1 FROM public.profiles WHERE username = final_username) THEN
        final_username := base_username || '_' || SUBSTRING(NEW.id::TEXT, 1, 4);
    END IF;

    INSERT INTO public.profiles (id, username, display_name, avatar_url)
    VALUES (
        NEW.id,
        final_username,
        COALESCE(NEW.raw_user_meta_data->>'display_name', final_username),
        COALESCE(NEW.raw_user_meta_data->>'avatar_url', '')
    )
    ON CONFLICT (id) DO NOTHING;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

DROP TRIGGER IF EXISTS on_auth_user_created ON auth.users;
CREATE TRIGGER on_auth_user_created
    AFTER INSERT ON auth.users
    FOR EACH ROW EXECUTE FUNCTION public.handle_new_user();

-- 3. Vector similarity search RPC for Smart AI Search
CREATE OR REPLACE FUNCTION public.match_posts(
    query_embedding vector(384),
    match_threshold DOUBLE PRECISION DEFAULT 0.25,
    match_count INTEGER DEFAULT 20
)
RETURNS TABLE (
    post_id UUID,
    similarity DOUBLE PRECISION
)
LANGUAGE sql STABLE
AS $$
    SELECT
        pe.post_id,
        1 - (pe.embedding <=> query_embedding) AS similarity
    FROM public.post_embeddings pe
    JOIN public.posts p ON p.id = pe.post_id
    WHERE p.moderation_status = 'approved'
      AND 1 - (pe.embedding <=> query_embedding) > match_threshold
    ORDER BY pe.embedding <=> query_embedding
    LIMIT match_count;
$$;

-- 4. Enable Row Level Security (RLS) on all tables
ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.user_interests ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.tribes ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.tribe_members ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.posts ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.post_media ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.hashtags ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.post_hashtags ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.comments ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.reactions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.follows ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.connection_requests ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.direct_messages ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.aura_transactions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.badges ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.user_badges ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.notifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.reports ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.moderation_audit_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.post_embeddings ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.search_history ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.ai_interaction_logs ENABLE ROW LEVEL SECURITY;

-- Profiles: public read, owner update (preventing aura_points / role tampering)
CREATE POLICY "Profiles are viewable by everyone" ON public.profiles FOR SELECT USING (TRUE);
CREATE POLICY "Users can insert own profile" ON public.profiles FOR INSERT WITH CHECK (auth.uid() = id);
CREATE POLICY "Users can update own profile safely" ON public.profiles FOR UPDATE
    USING (auth.uid() = id)
    WITH CHECK (
        auth.uid() = id
        AND aura_points = (SELECT p.aura_points FROM public.profiles p WHERE p.id = auth.uid())
        AND aura_level = (SELECT p.aura_level FROM public.profiles p WHERE p.id = auth.uid())
        AND role = (SELECT p.role FROM public.profiles p WHERE p.id = auth.uid())
    );

-- User Interests
CREATE POLICY "Interests are viewable by everyone" ON public.user_interests FOR SELECT USING (TRUE);
CREATE POLICY "Users manage own interests" ON public.user_interests FOR ALL USING (auth.uid() = user_id) WITH CHECK (auth.uid() = user_id);

-- Tribes
CREATE POLICY "Public tribes viewable by all, private by members" ON public.tribes FOR SELECT
    USING (
        is_private = FALSE
        OR EXISTS (SELECT 1 FROM public.tribe_members tm WHERE tm.tribe_id = id AND tm.user_id = auth.uid())
    );
CREATE POLICY "Authenticated users can create tribes" ON public.tribes FOR INSERT WITH CHECK (auth.uid() = created_by);
CREATE POLICY "Tribe creators can update their tribe" ON public.tribes FOR UPDATE USING (auth.uid() = created_by);

-- Tribe Members
CREATE POLICY "Tribe members viewable" ON public.tribe_members FOR SELECT USING (TRUE);
CREATE POLICY "Users can join/leave tribes" ON public.tribe_members FOR INSERT WITH CHECK (auth.uid() = user_id);
CREATE POLICY "Users can leave tribes" ON public.tribe_members FOR DELETE USING (auth.uid() = user_id);

-- Posts (Thoughts)
CREATE POLICY "Approved posts are viewable respecting tribe privacy" ON public.posts FOR SELECT
    USING (
        (moderation_status = 'approved' OR author_id = auth.uid())
        AND (
            tribe_id IS NULL
            OR EXISTS (SELECT 1 FROM public.tribes t WHERE t.id = tribe_id AND t.is_private = FALSE)
            OR EXISTS (SELECT 1 FROM public.tribe_members tm WHERE tm.tribe_id = posts.tribe_id AND tm.user_id = auth.uid())
        )
    );
CREATE POLICY "Users can create own posts" ON public.posts FOR INSERT WITH CHECK (auth.uid() = author_id);
CREATE POLICY "Users can update own posts" ON public.posts FOR UPDATE USING (auth.uid() = author_id);
CREATE POLICY "Users can delete own posts" ON public.posts FOR DELETE USING (auth.uid() = author_id);

-- Post Media, Hashtags
CREATE POLICY "Post media viewable" ON public.post_media FOR SELECT USING (TRUE);
CREATE POLICY "Authors manage post media" ON public.post_media FOR ALL
    USING (EXISTS (SELECT 1 FROM public.posts p WHERE p.id = post_id AND p.author_id = auth.uid()));

CREATE POLICY "Hashtags viewable" ON public.hashtags FOR SELECT USING (TRUE);
CREATE POLICY "Post hashtags viewable" ON public.post_hashtags FOR SELECT USING (TRUE);

-- Comments (Reverberations)
CREATE POLICY "Approved comments viewable" ON public.comments FOR SELECT USING (moderation_status = 'approved' OR author_id = auth.uid());
CREATE POLICY "Users create own comments" ON public.comments FOR INSERT WITH CHECK (auth.uid() = author_id);
CREATE POLICY "Users update own comments" ON public.comments FOR UPDATE USING (auth.uid() = author_id);
CREATE POLICY "Users delete own comments" ON public.comments FOR DELETE USING (auth.uid() = author_id);

-- Reactions (Echoes)
CREATE POLICY "Reactions viewable" ON public.reactions FOR SELECT USING (TRUE);
CREATE POLICY "Users manage own reactions" ON public.reactions FOR INSERT WITH CHECK (auth.uid() = user_id);
CREATE POLICY "Users remove own reactions" ON public.reactions FOR DELETE USING (auth.uid() = user_id);

-- Follows & Connection Requests (Soul Links)
CREATE POLICY "Follows viewable" ON public.follows FOR SELECT USING (TRUE);
CREATE POLICY "Users manage own follows" ON public.follows FOR INSERT WITH CHECK (auth.uid() = follower_id);
CREATE POLICY "Users remove own follows" ON public.follows FOR DELETE USING (auth.uid() = follower_id);

CREATE POLICY "Users view own connection requests" ON public.connection_requests FOR SELECT
    USING (auth.uid() = sender_id OR auth.uid() = receiver_id);
CREATE POLICY "Users send connection requests" ON public.connection_requests FOR INSERT
    WITH CHECK (auth.uid() = sender_id);
CREATE POLICY "Receivers update connection requests" ON public.connection_requests FOR UPDATE
    USING (auth.uid() = receiver_id OR auth.uid() = sender_id);

-- Direct Messages
CREATE POLICY "Users view own messages" ON public.direct_messages FOR SELECT
    USING (auth.uid() = sender_id OR auth.uid() = receiver_id);
CREATE POLICY "Users send messages" ON public.direct_messages FOR INSERT
    WITH CHECK (auth.uid() = sender_id);

-- Gamification (Read-only for users, server-side service role writes)
CREATE POLICY "Aura transactions viewable by owner" ON public.aura_transactions FOR SELECT USING (auth.uid() = user_id);
CREATE POLICY "Badges viewable by everyone" ON public.badges FOR SELECT USING (TRUE);
CREATE POLICY "User badges viewable by everyone" ON public.user_badges FOR SELECT USING (TRUE);

-- Notifications
CREATE POLICY "Users view own notifications" ON public.notifications FOR SELECT USING (auth.uid() = user_id);
CREATE POLICY "Users mark own notifications read" ON public.notifications FOR UPDATE USING (auth.uid() = user_id);

-- Reports & Moderation
CREATE POLICY "Users can create reports" ON public.reports FOR INSERT WITH CHECK (auth.uid() = reporter_id);
CREATE POLICY "Users view own reports" ON public.reports FOR SELECT USING (auth.uid() = reporter_id);

-- Search History
CREATE POLICY "Users manage own search history" ON public.search_history FOR ALL
    USING (auth.uid() = user_id) WITH CHECK (auth.uid() = user_id);

-- Post Embeddings (readable for search)
CREATE POLICY "Post embeddings viewable" ON public.post_embeddings FOR SELECT USING (TRUE);

-- Storage bucket for VibeNet media (avatars & thought images)
INSERT INTO storage.buckets (id, name, public)
VALUES ('vibenet-media', 'vibenet-media', TRUE)
ON CONFLICT (id) DO NOTHING;

CREATE POLICY "Public read access for vibenet-media" ON storage.objects
    FOR SELECT USING (bucket_id = 'vibenet-media');
CREATE POLICY "Authenticated users can upload to vibenet-media" ON storage.objects
    FOR INSERT WITH CHECK (bucket_id = 'vibenet-media' AND auth.role() = 'authenticated');
CREATE POLICY "Users can delete own objects in vibenet-media" ON storage.objects
    FOR DELETE USING (bucket_id = 'vibenet-media' AND auth.uid()::text = (storage.foldername(name))[1]);
