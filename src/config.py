
import os
import streamlit as st
from dotenv import load_dotenv

# Load local environment variables
load_dotenv()

# Read credentials from Streamlit Cloud Secrets
# If Secrets are unavailable, use local .env
try:
    SUPABASE_URL = st.secrets.get(
        "SUPABASE_URL",
        os.getenv("SUPABASE_URL")
    )

    SUPABASE_KEY = st.secrets.get(
        "SUPABASE_KEY",
        os.getenv("SUPABASE_KEY")
    )

except Exception:
    SUPABASE_URL = os.getenv("SUPABASE_URL")
    SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# Validate credentials
if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError(
        "Supabase credentials are missing. "
        "Configure Streamlit Secrets or your local .env file."
    )
