import streamlit as st
import time
import requests
from enum import Enum
from datetime import datetime

# --- Constants ---
API_URL = "http://localhost:8000"
STATE_URL = f"{API_URL}/state"
AUTH_LOGIN_URL = f"{API_URL}/auth/login"
AUTH_SIGNUP_URL = f"{API_URL}/auth/signup"

# --- State Enums ---
class ConnectionStatus(Enum):
    IDLE = "idle"         # Startup
    CONNECTING = "connecting"
    CONNECTED = "connected"
    DEGRADED = "degraded" # Slow or partial
    DISCONNECTED = "disconnected"

# --- State Management ---
def init_session_state():
    """Initialize all session state variables."""
    # Auth
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'username' not in st.session_state:
        st.session_state.username = None
    if 'role' not in st.session_state:
        st.session_state.role = None
    
    # Connection
    if 'connection_status' not in st.session_state:
        st.session_state.connection_status = ConnectionStatus.IDLE
    if 'connection_retry_count' not in st.session_state:
        st.session_state.connection_retry_count = 0
    if 'last_fetch_success' not in st.session_state:
        st.session_state.last_fetch_success = None
        
    # Data
    if 'history' not in st.session_state:
        st.session_state.history = []

def login_user(username, password):
    try:
        resp = requests.post(AUTH_LOGIN_URL, json={"username": username, "password": password})
        if resp.status_code == 200:
            data = resp.json()
            st.session_state.authenticated = True
            st.session_state.username = data['username']
            st.session_state.role = data['role']
            st.session_state.connection_status = ConnectionStatus.CONNECTING # Reset connection state
            st.rerun()
        else:
            st.error("Invalid credentials")
    except Exception as e:
        st.error(f"Login failed: {str(e)}")

def signup_user(username, password, role):
    try:
        resp = requests.post(AUTH_SIGNUP_URL, json={"username": username, "password": password, "role": role})
        if resp.status_code == 200:
            st.success("Account created! Please log in.")
        else:
            st.error(f"Signup failed: {resp.text}")
    except Exception as e:
        st.error(f"Signup failed: {str(e)}")

def logout_user():
    st.session_state.authenticated = False
    st.session_state.username = None
    st.session_state.role = None
    st.session_state.connection_status = ConnectionStatus.IDLE
    st.rerun()

def fetch_data_safe():
    """Robust data, handles connection state transition."""
    # Only fetch if authenticated
    if not st.session_state.authenticated:
        return None

    # Transition to CONNECTING if previously IDLE
    if st.session_state.connection_status == ConnectionStatus.IDLE:
        st.session_state.connection_status = ConnectionStatus.CONNECTING

    try:
        # Check if we should backoff
        # (Simple implementation: just try every time for now, but catch errors gracefully)
        
        response = requests.get(STATE_URL, timeout=3) # Short timeout
        
        if response.status_code == 200:
            st.session_state.connection_status = ConnectionStatus.CONNECTED
            st.session_state.last_fetch_success = time.time()
            st.session_state.connection_retry_count = 0
            return response.json()
        else:
             _handle_connection_error()
             return None

    except Exception:
        _handle_connection_error()
        return None

def _handle_connection_error():
    st.session_state.connection_retry_count += 1
    if st.session_state.connection_retry_count > 3:
        st.session_state.connection_status = ConnectionStatus.DISCONNECTED
    else:
        st.session_state.connection_status = ConnectionStatus.CONNECTING
