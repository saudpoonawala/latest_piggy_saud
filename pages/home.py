# pages/home.py - Dashboard home page

import streamlit as st
import pandas as pd
from components.ui import divider, card_row
from components.charts import (
    bar_spending_by_category,
    line_trend,
    pie_category_breakdown
)
from services.ai_service import generate_recommendation
from services.goal_service import load_goals, piggy_progress
from user_storage import load_user_data


def run():
    """Render the home dashboard"""
    st.header("🏠 Dashboard")
    
    # --- Authentication Guard ---
    if "logged_in" not in st.session_state or not st.session_state["logged_in"]:
        st.warning("⚠️ Please log in first.")
        return
    
    user_id = st.session_state.get("user_email")
    
    # --- Load User Data ---
    user_data = load_user_data(user_id) or {}
    transactions = user_data.get("transactions", [])
    
    if not transactions:
        st.info("📊 No statements uploaded yet.")
        st.write("👉 Go to **Upload** to add your first bank statement and start tracking your finances!")
        
        col1, col2 = st.columns([1, 3])
        with col1:
            if st.button("📄 Upload Statement", use_container_width=True):
                st.rerun()
        return
    
    # --- Convert to DataFrame ---
    df = pd.DataFrame(transactions)
    
    # Parse date column safely
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
    
    # Ensure required columns exist
    if "withdrawal" not in df.columns:
        df["withdrawal"] = 0.0
    if "deposit" not in df.columns:
        df["deposit"] = 0.0
    if "category" not in df.columns:
        df["category"] = "Uncategorized"
    
    # Compute amount (net)
    df["amount"] = df["deposit"] - df["withdrawal"]
    
    # --- Summary Metrics ---
    st.subheader("📊 Quick Summary")
    
    total_spent = df["withdrawal"].sum()
    total_deposit = df["deposit"].sum()
    net_flow = total_deposit - total_spent
    num_transactions = len(df)
    
    # Display metrics in cards
    card_row([
        {
            "title": "Total Spent",
            "value": f"${total_spent:,.2f}",
            "icon": "💸",
            "color": "#e74c3c"
        },
        {
            "title": "Total Deposits",
            "value": f"${total_deposit:,.2f}",
            "icon": "💰",
            "color": "#27ae60"
        },
        {
            "title": "Net Cash Flow",
            "value": f"${net_flow:,.2f}",
            "icon": "📈" if net_flow >= 0 else "📉",
            "color": "#3498db" if net_flow >= 0 else "#e67e22"
        },
        {
            "title": "Transactions",
            "value": str(num_transactions),
            "icon": "🧾",
            "color": "#9b59b6"
        }
    ])
    
    divider()
    
    # --- Spending by Category ---
    st.subheader("📂 Spending by Category")
    
    spend_by_cat = df.groupby("category")["withdrawal"].sum().reset_index()
    spend_by_cat = spend_by_cat[spend_by_cat["withdrawal"] > 0].sort_values("withdrawal", ascending=False)
    
    if len(spend_by_cat) > 0:
        col1, col2 = st.columns(2)
        
        with col1:
            bar_spending_by_category(
                spend_by_cat,
                x_col="category",
                y_col="withdrawal"
            )
        
        with col2:
            pie_category_breakdown(spend_by_cat, "category", "withdrawal")
    else:
        st.info("No categorized spending yet.")
    
    divider()
    
    # --- Trend Over Time ---
    st.subheader("📈 Spending Trend Over Time")
    
    if df["date"].isna().all():
        st.info("No valid dates found. Trend chart disabled.")
    else:
        # Group by month
        df_valid = df[df["date"].notna()].copy()
        df_valid["month"] = df_valid["date"].dt.to_period("M")
        
        df_date = (
            df_valid.groupby("month")["withdrawal"]
            .sum()
            .reset_index()
        )
        df_date["date"] = df_date["month"].dt.to_timestamp()
        
        if len(df_date) > 0:
            line_trend(df_date, "date", "withdrawal")
        else:
            st.info("Not enough data for trend analysis.")
    
    divider()
    
    # --- Goals Section ---
    st.subheader("🎯 Your Goals")
    
    goals = load_goals(user_id)
    if not goals:
        st.info("💡 You haven't created any goals yet.")
        st.write("👉 Visit the **Goals** page to set up savings targets!")
    else:
        # Display goals in columns
        num_cols = min(len(goals), 3)
        cols = st.columns(num_cols)
        
        for idx, g in enumerate(goals):
            with cols[idx % num_cols]:
                progress = piggy_progress(g.get("current", 0), g.get("target", 1))
                
                st.markdown(f"### 🎯 {g['name']}")
                st.write(f"**${g.get('current', 0):,.2f}** / ${g.get('target', 0):,.2f}")
                st.progress(progress)
                
                remaining = g.get("target", 0) - g.get("current", 0)
                if remaining > 0:
                    st.caption(f"${remaining:,.2f} remaining")
                else:
                    st.success("✅ Goal achieved!")
    
    divider()
    
    # --- AI Recommendation ---
    st.subheader("🤖 Smart Recommendation")
    
    try:
        spending_summary = spend_by_cat.set_index("category")["withdrawal"].to_dict()
        goals_summary = {g["name"]: g.get("target", 0) for g in goals}
        
        with st.spinner("🧠 Analyzing your finances..."):
            advice = generate_recommendation(spending_summary, goals_summary)
        
        st.info(advice)
    
    except Exception as e:
        st.warning("⚠️ AI recommendation temporarily unavailable.")
        st.caption(f"Error: {str(e)}")