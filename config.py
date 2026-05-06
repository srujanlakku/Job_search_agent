import os
from dotenv import load_dotenv
import streamlit as st

# Load environment variables from .env file if it exists
load_dotenv()

DEFAULT_MODEL = "gemini-2.5-flash"

def safe_get_streamlit_secret(key: str, default=None):
    """Safely fetch a secret from Streamlit, returning default if missing or outside ST context."""
    try:
        if key in st.secrets:
            return st.secrets[key]
    except Exception:
        pass
    return default

def get_api_key(sidebar_key: str | None = None) -> str | None:
    """Priority: sidebar_key > st.secrets > os.getenv"""
    if sidebar_key and sidebar_key.strip():
        return sidebar_key
    
    st_secret = safe_get_streamlit_secret("GEMINI_API_KEY")
    if st_secret:
        return st_secret
        
    return os.getenv("GEMINI_API_KEY")

def get_model_name(sidebar_model: str | None = None) -> str:
    """Priority: sidebar_model > st.secrets > os.getenv > DEFAULT_MODEL"""
    if sidebar_model and sidebar_model.strip():
        return sidebar_model
        
    st_secret = safe_get_streamlit_secret("GEMINI_MODEL")
    if st_secret:
        return st_secret
        
    return os.getenv("GEMINI_MODEL", DEFAULT_MODEL)

def get_optional_secret(key: str, default=None):
    """Get optional API keys for other providers (SerpApi, Adzuna, etc.)"""
    st_secret = safe_get_streamlit_secret(key)
    if st_secret:
        return st_secret
    return os.getenv(key, default)
