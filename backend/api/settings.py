import os
from pathlib import Path
from dotenv import load_dotenv

# Carrega o .env do backend/
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

class Settings:
    SUPABASE_PROJECT_REF: str = os.getenv("SUPABASE_PROJECT_REF", "")
    SUPABASE_SERVICE_ROLE_KEY: str = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")
    SUPABASE_DB_PASSWORD: str = os.getenv("SUPABASE_DB_PASSWORD", "")
    
    # Inicia a URL base com a URL explícita ou infere pelo REF do projeto
    SUPABASE_URL: str = os.getenv("SUPABASE_URL", "")
    if not SUPABASE_URL and SUPABASE_PROJECT_REF:
        SUPABASE_URL = f"https://{SUPABASE_PROJECT_REF}.supabase.co"

    EVOLUTION_API_URL: str = os.getenv("EVOLUTION_API_URL", "")
    EVOLUTION_API_KEY: str = os.getenv("EVOLUTION_API_KEY", "")

settings = Settings()
