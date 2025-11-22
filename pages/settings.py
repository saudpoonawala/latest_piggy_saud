# pages/settings.py - Settings page

import streamlit as st
from services.bank_service import get_bank_status, connect_bank
from user_storage import load_user_data, save_user_data
from auth.auth_utils import delete_account
import shutil
from pathlib import Path


def run():
    """Render the settings page"""
    st.header("⚙️ Settings")
    
    # ----------------------------
    # 🔒 AUTH CHECK
    # ----------------------------
    if "logged_in" not in st.session_state or not st.session_state["logged_in"]:
        st.warning("⚠️ Please log in first.")
        return
    
    user_id = st.session_state.get("user_email")
    
    # Load user data
    user_data = load_user_data(user_id) or {}
    
    # ----------------------------
    # PROFILE SECTION
    # ----------------------------
    st.subheader("👤 Profile Settings")
    
    profile_name = user_data.get("profile_name", "")
    profile_email = user_data.get("profile_email", user_id)
    
    with st.form("profile_form"):
        name = st.text_input("Name", value=profile_name, placeholder="Your full name")
        email = st.text_input("Email", value=profile_email, disabled=True, 
                             help="Email cannot be changed")
        
        submitted = st.form_submit_button("💾 Save Profile", use_container_width=True)
        
        if submitted:
            user_data["profile_name"] = name
            user_data["profile_email"] = email
            save_user_data(user_id, user_data)
            st.success("✅ Profile updated successfully!")
    
    st.markdown("---")
    
    # ----------------------------
    # BANK CONNECTION
    # ----------------------------
    st.subheader("🏦 Bank Connection")
    st.write("Connect your bank account for automatic transaction syncing (coming soon).")
    
    bank_info = get_bank_status(user_id)
    
    if bank_info.get("connected", False):
        st.success(f"✅ Connected to: **{bank_info.get('bank_name')}**")
        
        if st.button("🔌 Disconnect Bank"):
            connect_bank(user_id, None)
            st.success("✅ Bank disconnected")
            st.rerun()
    else:
        st.warning("⚠️ No bank connected yet.")
        
        with st.form("bank_form"):
            bank_name = st.selectbox(
                "Select Your Bank",
                ["", "CIBC", "TD Bank", "RBC", "BMO", "Scotiabank", "Tangerine", "Other"]
            )
            
            connect_btn = st.form_submit_button("🔗 Connect Bank", use_container_width=True)
            
            if connect_btn:
                if bank_name and bank_name != "":
                    connect_bank(user_id, bank_name)
                    st.success(f"✅ Connected to **{bank_name}** successfully!")
                    st.rerun()
                else:
                    st.error("❌ Please select a bank.")
    
    st.markdown("---")
    
    # ----------------------------
    # APP PREFERENCES
    # ----------------------------
    st.subheader("📱 App Preferences")
    
    notify = st.checkbox(
        "Enable notifications for savings goals",
        value=user_data.get("notify", False),
        help="Get notified when you're close to reaching your savings goals"
    )
    
    dark_mode = st.checkbox(
        "Dark mode (experimental)",
        value=user_data.get("dark_mode", False),
        help="Enable dark theme"
    )
    
    # Save preferences
    user_data["notify"] = notify
    user_data["dark_mode"] = dark_mode
    save_user_data(user_id, user_data)
    
    st.write(
        f"**Notifications**: {'Enabled ✅' if notify else 'Disabled ❌'}"
    )
    st.write(
        f"**Dark Mode**: {'Enabled 🌙' if dark_mode else 'Disabled ☀️'}"
    )
    
    st.markdown("---")
    
    # ----------------------------
    # DATA MANAGEMENT
    # ----------------------------
    st.subheader("💾 Data Management")
    
    num_transactions = len(user_data.get("transactions", []))
    st.write(f"📊 Total transactions stored: **{num_transactions}**")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🗑️ Clear All Transactions", use_container_width=True):
            if "confirm_clear" not in st.session_state:
                st.session_state["confirm_clear"] = True
                st.warning("⚠️ Click again to confirm deletion")
            else:
                user_data["transactions"] = []
                save_user_data(user_id, user_data)
                st.success("✅ All transactions cleared")
                del st.session_state["confirm_clear"]
                st.rerun()
    
    with col2:
        if st.button("📥 Export Data (CSV)", use_container_width=True):
            if num_transactions > 0:
                import pandas as pd
                df = pd.DataFrame(user_data.get("transactions", []))
                csv = df.to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="⬇️ Download CSV",
                    data=csv,
                    file_name=f"piggy_transactions_{user_id}.csv",
                    mime="text/csv",
                    use_container_width=True
                )
            else:
                st.info("No transactions to export")
    
    st.markdown("---")
    
    # ----------------------------
    # LOG OUT
    # ----------------------------
    st.subheader("🚪 Account Actions")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🚪 Log Out", use_container_width=True):
            st.session_state["logged_in"] = False
            st.session_state["user_email"] = None
            st.success("✅ Logged out successfully")
            st.rerun()
    
    with col2:
        if st.button("🗑️ Delete Account", use_container_width=True, type="secondary"):
            if "confirm_delete" not in st.session_state:
                st.session_state["confirm_delete"] = True
                st.error("⚠️ **WARNING**: This will permanently delete your account and all data!")
                st.write("Click again to confirm deletion")
            else:
                # Delete user data
                try:
                    # Delete account
                    delete_account(user_id)
                    
                    # Delete user data files
                    user_data_path = Path("user_data")
                    if user_data_path.exists():
                        # You may want to delete user-specific files here
                        pass
                    
                    st.success("✅ Account deleted successfully")
                    st.session_state["logged_in"] = False
                    st.session_state["user_email"] = None
                    del st.session_state["confirm_delete"]
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Error deleting account: {e}")
    
    st.markdown("---")
    st.caption("💡 **Need help?** Contact support at support@piggyapp.com")