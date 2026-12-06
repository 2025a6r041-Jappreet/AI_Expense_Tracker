from supabase import create_client, Client
from src.config import SUPABASE_URL, SUPABASE_KEY


# Default client for database connection checks
supabase: Client = create_client(
    SUPABASE_URL,
    SUPABASE_KEY
)


# Create a separate client for each logged-in user
def create_user_client() -> Client:
    return create_client(
        SUPABASE_URL,
        SUPABASE_KEY
    )
