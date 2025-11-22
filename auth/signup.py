# auth/signup.py - Signup page

import streamlit as st
import re
from auth.auth_utils import create_account


def validate_email(email: str) -> bool:
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def run():
    """Render the signup page"""
    st.title("📝 Create a Piggy Account")
    st.write("Join Piggy to start tracking your finances intelligently!")
    
    with st.form("signup_form", clear_on_submit=True):
        email = st.text_input(
            "Email",
            placeholder="your.email@example.com",
            help="We'll use this as your username"
        )
        password = st.text_input(
            "Password",
            type="password",
            help="Minimum 6 characters"
        )
        confirm = st.text_input(
            "Confirm Password",
            type="password",
            help="Re-enter your password"
        )
        
        col1, col2 = st.columns([1, 1])
        with col1:
            submit = st.form_submit_button("✅ Sign Up", use_container_width=True)
        
        if submit:
            # Validation
            if not email or not password or not confirm:
                st.error("❌ All fields are required.")
                return
            
            if not validate_email(email):
                st.error("❌ Please enter a valid email address.")
                return
            
            if password != confirm:
                st.error("❌ Passwords do not match.")
                return
            
            if len(password) < 6:
                st.error("❌ Password must be at least 6 characters long.")
                return
            
            # Create account
            success = create_account(email, password)
            
            if success:
                st.success("✅ Account created successfully!")
                st.info("👉 Please select **Login** from the sidebar to sign in.")
            else:
                st.error("❌ An account with this email already exists.")
    
    st.markdown("---")
    st.info("💡 Already have an account? Select **Login** from the sidebar.")