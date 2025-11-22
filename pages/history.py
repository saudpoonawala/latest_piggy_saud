# pages/history.py - Transaction history page

import streamlit as st
import pandas as pd
from user_storage import load_user_data
from components.ui import divider


def run():
    """Render the transaction history page"""
    st.header("📂 Upload & Transaction History")
    
    # --- Login protection ---
    if "logged_in" not in st.session_state or not st.session_state["logged_in"]:
        st.warning("⚠️ Please log in first.")
        return
    
    user_id = st.session_state.get("user_email")
    user_data = load_user_data(user_id) or {}
    
    transactions = user_data.get("transactions", [])
    
    if not transactions:
        st.info("📊 No uploads yet – upload a statement to get started.")
        st.write("👉 Go to the **Upload** page to add your first bank statement.")
        
        col1, col2 = st.columns([1, 3])
        with col1:
            if st.button("📄 Upload Statement", use_container_width=True):
                st.rerun()
        return
    
    # Convert to DataFrame
    df = pd.DataFrame(transactions)
    
    # Clean & prepare columns
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
    
    if "category" not in df.columns:
        df["category"] = "Uncategorized"
    
    if "withdrawal" not in df.columns:
        df["withdrawal"] = 0.0
    
    if "deposit" not in df.columns:
        df["deposit"] = 0.0
    
    # Compute net amount
    df["amount"] = df["deposit"] - df["withdrawal"]
    
    # Sort newest first
    df = df.sort_values(by="date", ascending=False, na_position="last")
    
    # ================================
    # 📊 Summary Stats
    # ================================
    st.subheader("📊 Summary")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Transactions",
            len(df),
            help="Total number of transactions"
        )
    
    with col2:
        st.metric(
            "Total Spent",
            f"${df['withdrawal'].sum():,.2f}",
            help="Total amount withdrawn/spent"
        )
    
    with col3:
        st.metric(
            "Total Deposited",
            f"${df['deposit'].sum():,.2f}",
            help="Total amount deposited"
        )
    
    with col4:
        net_flow = df["deposit"].sum() - df["withdrawal"].sum()
        st.metric(
            "Net Flow",
            f"${net_flow:,.2f}",
            delta=f"${net_flow:,.2f}",
            delta_color="normal" if net_flow >= 0 else "inverse",
            help="Net cash flow (deposits - withdrawals)"
        )
    
    divider()
    
    # ================================
    # 🔍 Filters
    # ================================
    st.subheader("🔎 Filter Transactions")
    
    col1, col2, col3, col4 = st.columns(4)
    
    # Category filter
    with col1:
        categories = ["All"] + sorted(df["category"].unique().tolist())
        selected_category = st.selectbox("Category", categories)
    
    # Month filter
    with col2:
        df["month"] = df["date"].dt.to_period("M").astype(str)
        df["month"] = df["month"].fillna("No Date")
        months = ["All"] + sorted(df["month"].unique().tolist(), reverse=True)
        selected_month = st.selectbox("Month", months)
    
    # Transaction type filter
    with col3:
        trans_type = st.selectbox(
            "Type",
            ["All", "Withdrawals", "Deposits"]
        )
    
    # Search filter
    with col4:
        search_text = st.text_input("Search", placeholder="Search description...")
    
    # Apply filters
    filtered_df = df.copy()
    
    if selected_category != "All":
        filtered_df = filtered_df[filtered_df["category"] == selected_category]
    
    if selected_month != "All":
        filtered_df = filtered_df[filtered_df["month"] == selected_month]
    
    if trans_type == "Withdrawals":
        filtered_df = filtered_df[filtered_df["withdrawal"] > 0]
    elif trans_type == "Deposits":
        filtered_df = filtered_df[filtered_df["deposit"] > 0]
    
    if search_text.strip() != "":
        filtered_df = filtered_df[
            filtered_df["description"].str.contains(
                search_text, 
                case=False, 
                na=False
            )
        ]
    
    divider()
    
    # ================================
    # 📋 Display Table
    # ================================
    st.subheader(f"📄 Transaction History ({len(filtered_df)} transactions)")
    
    if filtered_df.empty:
        st.warning("⚠️ No transactions match your filters.")
        st.info("💡 Try adjusting your filter criteria.")
    else:
        # Format display columns
        display_df = filtered_df[[
            "date", 
            "description", 
            "category", 
            "withdrawal", 
            "deposit", 
            "amount"
        ]].copy()
        
        # Format date
        display_df["date"] = display_df["date"].dt.strftime("%Y-%m-%d")
        display_df["date"] = display_df["date"].fillna("No Date")
        
        # Format currency columns
        for col in ["withdrawal", "deposit", "amount"]:
            display_df[col] = display_df[col].apply(lambda x: f"${x:,.2f}")
        
        # Rename columns for display
        display_df.columns = [
            "Date",
            "Description",
            "Category",
            "Withdrawal",
            "Deposit",
            "Net Amount"
        ]
        
        # Display with custom styling
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
            height=400
        )
        
        # Show summary of filtered data
        st.caption(
            f"💰 Filtered totals: "
            f"Withdrawals: ${filtered_df['withdrawal'].sum():,.2f} | "
            f"Deposits: ${filtered_df['deposit'].sum():,.2f} | "
            f"Net: ${(filtered_df['deposit'].sum() - filtered_df['withdrawal'].sum()):,.2f}"
        )
    
    divider()
    
    # ================================
    # 📥 Download Section
    # ================================
    st.subheader("⬇️ Download Transaction Data")
    
    col1, col2, col3 = st.columns([1, 1, 2])
    
    with col1:
        # Download filtered data
        if not filtered_df.empty:
            try:
                csv_filtered = filtered_df.to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="📥 Download Filtered (CSV)",
                    data=csv_filtered,
                    file_name=f"{user_id}_filtered_transactions.csv",
                    mime="text/csv",
                    use_container_width=True,
                    help="Download currently filtered transactions"
                )
            except Exception as e:
                st.error(f"❌ Error preparing filtered CSV: {e}")
        else:
            st.button(
                "📥 Download Filtered (CSV)",
                disabled=True,
                use_container_width=True
            )
    
    with col2:
        # Download all data
        try:
            csv_all = df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="📥 Download All (CSV)",
                data=csv_all,
                file_name=f"{user_id}_all_transactions.csv",
                mime="text/csv",
                use_container_width=True,
                help="Download all transactions"
            )
        except Exception as e:
            st.error(f"❌ Error preparing CSV: {e}")
    
    divider()
    
    # ================================
    # 📊 Quick Stats by Category
    # ================================
    st.subheader("📊 Spending by Category")
    
    category_summary = (
        filtered_df.groupby("category")
        .agg({
            "withdrawal": "sum",
            "deposit": "sum"
        })
        .reset_index()
        .sort_values("withdrawal", ascending=False)
    )
    
    if not category_summary.empty:
        # Format for display
        category_summary["withdrawal"] = category_summary["withdrawal"].apply(
            lambda x: f"${x:,.2f}"
        )
        category_summary["deposit"] = category_summary["deposit"].apply(
            lambda x: f"${x:,.2f}"
        )
        category_summary.columns = ["Category", "Total Spent", "Total Deposited"]
        
        st.dataframe(
            category_summary,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No category data available for filtered transactions.")
    
    divider()
    
    st.caption(
        "💡 **Tip**: Use filters to analyze specific time periods or categories. "
        "Export your data to CSV for use in spreadsheets or other financial tools."
    )