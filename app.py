# app.py - Main application with authentication

import streamlit as st
from components.ui import set_page_config, show_logo
from pages import home, upload, history, goals, settings
from auth import login, signup

PAGES = {
    "Home": home,
    "Upload": upload,
    "History": history,
    "Goals": goals,
    "Settings": settings,
}

AUTH_PAGES = {
    "Login": login,
    "Sign Up": signup,
}


def main():
    set_page_config()
    
    # Initialize session state
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False
    if "user_email" not in st.session_state:
        st.session_state["user_email"] = None

    # Sidebar branding
    show_logo(location="sidebar", width=120)
    st.sidebar.title("Piggy Financial Advisor")

    # Authentication flow
    if not st.session_state["logged_in"]:
        show_logo(location="main", width=150)
        choice = st.sidebar.radio("Account", list(AUTH_PAGES.keys()))
        
        try:
            AUTH_PAGES[choice].run()
        except Exception as e:
            st.error(f"⚠️ Authentication Error: {e}")
            st.info("Please try again or contact support.")
        return

    # Logged in: show logout and navigation
    st.sidebar.markdown("---")
    if st.sidebar.button("🚪 Logout", use_container_width=True):
        st.session_state["logged_in"] = False
        st.session_state["user_email"] = None
        st.rerun()

    st.sidebar.markdown("---")
    choice = st.sidebar.radio("Navigation", list(PAGES.keys()))
    page = PAGES.get(choice)

    # Render selected page with error handling
    try:
        page.run()
    except Exception as e:
        st.error(f"⚠️ Error loading page: {e}")
        st.info("Check console logs for details or try refreshing the page.")
        import traceback
        with st.expander("🔍 Debug Information"):
            st.code(traceback.format_exc())


if __name__ == "__main__":
    main()