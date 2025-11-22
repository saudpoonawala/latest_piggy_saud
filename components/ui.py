# components/ui.py - UI components

import streamlit as st
from pathlib import Path


def set_page_config():
    """Configure the Streamlit app with consistent page settings"""
    st.set_page_config(
        page_title="Piggy Financial Advisor",
        page_icon="🐷",
        layout="wide",
        initial_sidebar_state="expanded"
    )


def show_logo(location="main", width=140):
    """
    Display the app logo
    
    Args:
        location: "main" (centered at top) or "sidebar"
        width: Width of the logo in pixels
    """
    # Try multiple possible logo paths
    logo_paths = [
        Path("assets/piggy_logo.png"),
        Path("assets/logo.png"),
        Path("piggy_logo.png")
    ]
    
    logo_path = None
    for path in logo_paths:
        if path.exists():
            logo_path = path
            break
    
    if logo_path:
        if location == "sidebar":
            st.sidebar.image(str(logo_path), width=width)
        else:
            # Center the logo
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                st.image(str(logo_path), width=width)
    else:
        # Fallback: simple emoji
        if location == "sidebar":
            st.sidebar.markdown("### 🐷 **Piggy**")
        else:
            st.markdown("# 🐷")


def card(title: str, value: str, icon: str = "", color: str = "#2C3E50"):
    """
    Render a styled card with optional icon and colored background
    
    Args:
        title: Card title
        value: Main value to display
        icon: Optional emoji icon
        color: Background color (hex)
    """
    st.markdown(
        f"""
        <div style="
            background:{color};
            padding:18px;
            border-radius:10px;
            color:white;
            margin-top:5px;
            box-shadow:0 2px 4px rgba(0,0,0,0.15);
        ">
            <div style="font-size:16px; font-weight:600; margin-bottom:5px;">
                {icon} {title}
            </div>
            <div style="font-size:28px; font-weight:700;">
                {value}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def card_row(cards: list):
    """
    Render a responsive row of cards
    
    Args:
        cards: List of dicts with keys: title, value, icon (optional), color (optional)
        
    Example:
        card_row([
            {"title": "Total Spent", "value": "$1,234", "icon": "💰", "color": "#e74c3c"},
            {"title": "Savings", "value": "$500", "icon": "💵", "color": "#27ae60"}
        ])
    """
    cols = st.columns(len(cards))
    for col, card_obj in zip(cols, cards):
        with col:
            card(
                title=card_obj.get("title", ""),
                value=card_obj.get("value", ""),
                icon=card_obj.get("icon", ""),
                color=card_obj.get("color", "#2C3E50")
            )


def divider():
    """Render a horizontal divider line"""
    st.markdown("<hr style='margin:25px 0;'>", unsafe_allow_html=True)


def metric_card(label: str, value: str, delta: str = None, delta_color: str = "normal"):
    """
    Styled metric card (alternative to st.metric)
    
    Args:
        label: Metric label
        value: Metric value
        delta: Change amount (optional)
        delta_color: "normal", "inverse", or "off"
    """
    delta_html = ""
    if delta:
        color = "green" if delta_color == "normal" else "red" if delta_color == "inverse" else "gray"
        delta_html = f'<div style="color:{color}; font-size:14px;">{delta}</div>'
    
    st.markdown(
        f"""
        <div style="
            border: 1px solid #e0e0e0;
            border-radius: 8px;
            padding: 15px;
            background: white;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        ">
            <div style="color: #666; font-size: 14px; margin-bottom: 5px;">{label}</div>
            <div style="font-size: 28px; font-weight: 700; color: #333;">{value}</div>
            {delta_html}
        </div>
        """,
        unsafe_allow_html=True
    )