from supabase import create_client, Client
from backend.api.settings import settings

def get_supabase_client() -> Client:
    """
    Retorna o cliente do Supabase utilizando a service_role key.
    Utilizada pelo backend para interações sistêmicas seguras.
    """
    if not settings.SUPABASE_URL or not settings.SUPABASE_SERVICE_ROLE_KEY:
        raise ValueError("SUPABASE_URL e SUPABASE_SERVICE_ROLE_KEY precisam estar configuradas.")
    return create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_ROLE_KEY)
