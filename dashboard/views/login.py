import streamlit as st
from dashboard.state import login_user, signup_user

def render_login():
    """Renders the Login Logic."""
    if st.session_state.authenticated:
        return
    # Ensure strict clean slate for Login UI
    
    c1, c2, c3 = st.columns([1, 1, 1])
    with c2:
        st.markdown("<br><br><br>", unsafe_allow_html=True)
        st.markdown("## 🔒 Restricted Access")
        st.markdown("Please log in to access Fleet Command.")
        
        tab_login, tab_signup = st.tabs(["Login", "Sign Up"])
        
        with tab_login:
            l_user = st.text_input("Username", key="l_u")
            l_pass = st.text_input("Password", type="password", key="l_p")
            if st.button("Enter Control Room", type="primary"):
                login_user(l_user, l_pass)
        
        with tab_signup:
            s_user = st.text_input("New Username", key="s_u")
            s_pass = st.text_input("New Password", type="password", key="s_p")
            s_role = st.selectbox("Role", ["Admin", "Engineer", "Viewer"], key="s_r")
            if st.button("Create Account"):
                signup_user(s_user, s_pass, s_role)
