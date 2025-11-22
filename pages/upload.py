# pages/upload.py - Upload bank statement page

import streamlit as st
import pandas as pd
import os
from services.pdf_service import extract_transactions
from user_storage import load_user_data, save_user_data
from components.ui import divider
from components.charts import bar_spending_by_category, pie_category_breakdown


def run():
    """Render the upload page"""
    st.header("📄 Upload Bank Statement")
    
    # --- Login protection ---
    if "logged_in" not in st.session_state or not st.session_state["logged_in"]:
        st.warning("⚠️ Please log in first.")
        return
    
    user_id = st.session_state.get("user_email")
    user_data = load_user_data(user_id) or {"transactions": []}
    
    st.write("Upload your PDF bank statement to automatically extract and categorize transactions.")
    
    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type=["pdf"],
        help="Supported banks: CIBC, TD, RBC, BMO, Scotiabank, and most modern e-statements"
    )
    
    if uploaded_file:
        st.success(f"✅ PDF uploaded: **{uploaded_file.name}**")
        
        col1, col2 = st.columns([1, 3])
        with col1:
            process_btn = st.button("🔄 Process PDF", use_container_width=True)
        
        if process_btn:
            temp_path = "temp_uploaded.pdf"
            
            try:
                # Save uploaded PDF temporarily
                with open(temp_path, "wb") as f:
                    f.write(uploaded_file.read())
                
                with st.spinner("🔍 Extracting transactions from PDF..."):
                    # Extract transactions
                    df = extract_transactions(temp_path)
                
                # Clean up temp file
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                
                if df is None or df.empty:
                    st.error("❌ No usable transactions found in this PDF.")
                    st.info("💡 Make sure the PDF contains a transaction table with dates and amounts.")
                    return
                
                # =============================
                #    SHOW TRANSACTIONS
                # =============================
                st.subheader("📊 Extracted Transactions")
                st.write(f"Found **{len(df)}** transactions")
                
                # Show preview
                st.dataframe(
                    df[["date", "description", "withdrawal", "deposit", "category"]],
                    use_container_width=True,
                    hide_index=True
                )
                
                # =============================
                #     PREVIEW CHARTS
                # =============================
                if "withdrawal" in df.columns and df["withdrawal"].sum() > 0:
                    st.subheader("📈 Spending Breakdown")
                    
                    spend_by_cat = (
                        df.groupby("category")["withdrawal"]
                        .sum()
                        .reset_index()
                        .sort_values("withdrawal", ascending=False)
                    )
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        bar_spending_by_category(spend_by_cat, "category", "withdrawal")
                    with col2:
                        pie_category_breakdown(spend_by_cat, "category", "withdrawal")
                
                divider()
                
                # =============================
                # SAVE TO USER HISTORY
                # =============================
                st.subheader("💾 Save to History")
                
                col1, col2 = st.columns([1, 3])
                with col1:
                    save_btn = st.button("💾 Save Transactions", use_container_width=True)
                
                if save_btn:
                    try:
                        # Merge with existing transactions
                        old_df = pd.DataFrame(user_data.get("transactions", []))
                        new_df = pd.concat([old_df, df], ignore_index=True)
                        
                        # Remove duplicates based on date and description
                        new_df = new_df.drop_duplicates(
                            subset=["date", "description", "withdrawal", "deposit"],
                            keep="last"
                        )
                        
                        user_data["transactions"] = new_df.to_dict("records")
                        save_user_data(user_id, user_data)
                        
                        st.success("✅ Transactions saved to your history!")
                        st.info("👉 Go to the **History** page to view all uploads.")
                    except Exception as e:
                        st.error(f"❌ Error saving transactions: {e}")
            
            except Exception as e:
                st.error(f"❌ Error processing PDF: {str(e)}")
                st.info("💡 Please ensure the PDF is a valid bank statement with a transaction table.")
                
                # Clean up temp file on error
                if os.path.exists(temp_path):
                    os.remove(temp_path)
    
    divider()
    st.caption("📌 **Supported PDFs**: CIBC, TD, RBC, BMO, Scotiabank, and most modern e-statements.")
    st.caption("⚠️ **Note**: PDFs must contain a clear transaction table with dates, descriptions, and amounts.")