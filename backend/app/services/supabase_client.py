from functools import lru_cache
from flask import current_app
from supabase import create_client, Client
from app.utils.error_handlers import AppError


@lru_cache(maxsize=2)
def _build_client(url: str, key: str) -> Client:
    return create_client(url, key)


def get_supabase_admin() -> Client:
    """Returns a Supabase client using the service_role key (server-side only)."""
    url = current_app.config.get("SUPABASE_URL")
    key = current_app.config.get("SUPABASE_SERVICE_ROLE_KEY")
    if not url or not key:
        raise AppError(
            "Supabase server credentials are not configured (SUPABASE_URL / SUPABASE_SERVICE_ROLE_KEY).",
            503,
            "SUPABASE_NOT_CONFIGURED",
        )
    return _build_client(url, key)


def get_supabase_anon() -> Client:
    """Returns a Supabase client using the anon key."""
    url = current_app.config.get("SUPABASE_URL")
    key = current_app.config.get("SUPABASE_ANON_KEY")
    if not url or not key:
        raise AppError(
            "Supabase client credentials are not configured (SUPABASE_URL / SUPABASE_ANON_KEY).",
            503,
            "SUPABASE_NOT_CONFIGURED",
        )
    return _build_client(url, key)
