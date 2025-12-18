import streamlit as st
import time

# Must be first
st.set_page_config(
    page_title="Railway Fleet Command",
    page_icon="🚆",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Path Setup ---
import sys
import os
# Add the project root (.. from dashboard/) to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import Views and State
from dashboard.state import init_session_state
from dashboard.views.login import render_login
from dashboard.views.main import render_dashboard

# --- Load Enterprise CSS ---
def load_css(file_name):
    try:
        with open(file_name) as f:
            st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
    except FileNotFoundError:
        st.warning("CSS file not found. Falling back to default.")

# Apply Global Styles
load_css("dashboard/style_enterprise.css")

# Initialize State
init_session_state()

# --- Main Router (st.navigation) ---
def main():
    # Define Pages
    login_page = st.Page(render_login, title="Login", icon="🔒")
    dashboard_page = st.Page(render_dashboard, title="Fleet Dashboard", icon="🚆")

    # Strict Routing Logic
    if st.session_state.authenticated:
        pg = st.navigation([dashboard_page], position="hidden")
    else:
        pg = st.navigation([login_page], position="hidden")
    
    pg.run()

if __name__ == "__main__":
    main()
