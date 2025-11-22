# auth/login.py - Login page

import streamlit as st
from auth.auth_utils import validate_login


def run():
    """Render the login page"""
    st.title("🔐 Piggy Login")
    st.write("Welcome back! Please log in to access your financial dashboard.")
    
    with st.form("login_form", clear_on_submit=False):
        email = st.text_input(
            "Email", 
            placeholder="your.email@example.com",
            help="Enter the email you used to sign up"
        )
        password = st.text_input(
            "Password", 
            type="password",
            help="Enter your password"
        )
        
        col1, col2 = st.columns([1, 1])
        with col1:
            submit = st.form_submit_button("🔓 Log In", use_container_width=True)
        
        if submit:
            if not email or not password:
                st.error("❌ Please enter both email and password.")
                return
            
            if validate_login(email, password):
                st.session_state["user_email"] = email
                st.session_state["logged_in"] = True
                st.success("✅ Login successful! Redirecting...")
                st.rerun()
            else:
                st.error("❌ Invalid email or password. Please try again.")
    
    st.markdown("---")
    st.info("💡 Don't have an account? Select **Sign Up** from the sidebar.")