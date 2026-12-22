import streamlit as st
import pandas as pd
import json, io, uuid, math, time
from datetime import date, datetime, timedelta
from html import escape

st.set_page_config(page_title="CivilAI Nepal Professional Edition — Phase 6", page_icon="🏗️", layout="wide", initial_sidebar_state="expanded")

# Persist Supabase login across browser refreshes using encrypted browser cookies.
try:
    from streamlit_cookies_controller import CookieController
    from cryptography.fernet import Fernet, InvalidToken
    import hashlib, base64
except ImportError as exc:
    st.error(f"Missing login-persistence dependency: {exc}. Check requirements.txt and reboot the app.")
    st.stop()

cookie_password = st.secrets.get("COOKIE_PASSWORD", "")
if not cookie_password:
    st.error("Login persistence is not configured. Add COOKIE_PASSWORD in Streamlit Cloud → App settings → Secrets.")
    st.code('COOKIE_PASSWORD = "YOUR_OWN_LONG_RANDOM_PRIVATE_VALUE"', language="toml")
    st.stop()

_cookie_key = base64.urlsafe_b64encode(hashlib.sha256(cookie_password.encode("utf-8")).digest())
_cookie_cipher = Fernet(_cookie_key)
civilai_cookie_controller = CookieController(key="civilai_auth_cookie_controller")

def save_auth_cookies(access_token, refresh_token):
    payload = json.dumps({"access_token": access_token or "", "refresh_token": refresh_token or ""}).encode("utf-8")
    encrypted_payload = _cookie_cipher.encrypt(payload).decode("utf-8")
    civilai_cookie_controller.set("civilai_auth_session", encrypted_payload, max_age=60*60*24*30)

def clear_auth_cookies():
    civilai_cookie_controller.remove("civilai_auth_session")

def read_auth_cookies(cookie_snapshot=None):
    """Read the encrypted session from the browser-cookie snapshot."""
