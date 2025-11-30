"""Supabase client initialization."""
from supabase import create_client, Client
from backend.app.config import settings


class SupabaseClient:
    """Singleton Supabase client wrapper."""

    _client: Client = None
    _admin_client: Client = None

    @classmethod
    def get_client(cls) -> Client:
        """Get the public Supabase client (uses anon key)."""
        if cls._client is None:
            cls._client = create_client(settings.supabase_url, settings.supabase_key)
        return cls._client

    @classmethod
    def get_admin_client(cls) -> Client:
        """Get the admin Supabase client (uses service key)."""
        if cls._admin_client is None:
            if not settings.supabase_service_key:
                raise ValueError("SUPABASE_SERVICE_KEY is required for admin operations")
            cls._admin_client = create_client(
                settings.supabase_url, settings.supabase_service_key
            )
        return cls._admin_client


# Convenience functions
def get_supabase() -> Client:
    """Get Supabase client (public)."""
    return SupabaseClient.get_client()


def get_supabase_admin() -> Client:
    """Get Supabase admin client (service role)."""
    return SupabaseClient.get_admin_client()

