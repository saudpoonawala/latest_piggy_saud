# services/pdf_service.py - PDF extraction and transaction parsing

import pdfplumber
import pandas as pd
import re
from datetime import datetime
from services.ai_service import categorize_transactions_gemini


# -------------------------
#  Keyword Fallback Categories
# -------------------------
KEYWORD_MAP = {
    "starbucks": "Coffee Shops",
    "tim hortons": "Coffee Shops",
    "mcdonald": "Restaurants",
    "burger king": "Restaurants",
    "subway": "Restaurants",
    "uber": "Transportation",
    "lyft": "Transportation",
    "amazon": "Shopping",
    "walmart": "Shopping",
    "target": "Shopping",
    "costco": "Groceries",
    "sobeys": "Groceries",
    "metro": "Groceries",
    "loblaws": "Groceries",
    "shoppers": "Pharmacy",
    "rexall": "Pharmacy",
    "cineplex": "Entertainment",
    "netflix": "Subscriptions",
    "spotify": "Subscriptions",
    "prime": "Subscriptions",
    "disney": "Subscriptions",
    "phone": "Utilities",
    "hydro": "Utilities",
    "enbridge": "Utilities",
    "rogers": "Utilities",
    "bell": "Utilities",
    "e-transfer": "Transfer",
    "etransfer": "Transfer",
    "interac": "Transfer",
    "atm": "Cash Withdrawal",
    "withdrawal": "Cash Withdrawal",
}


def clean_merchant(description: str) -> str:
    """Normalize merchant names for cleaner categorization"""
    d = description.lower()
    
    # Remove transaction codes & noise
    d = re.sub(r"(www\.|sq \*|pos |visa |mastercard |debit |purchase )", "", d)
    d = re.sub(r"[#\d]{5,}", "", d)  # remove long digit sequences
    d = re.sub(r"\s{2,}", " ", d).strip()
    
    # Capitalize properly
    return d.title()


def simple_keyword_category(description: str) -> str:
    """Fallback categorization using keyword matching"""
    d = description.lower()
    
    for key, cat in KEYWORD_MAP.items():
        if key in d:
            return cat
    
    return "Miscellaneous"


def extract_transactions(pdf_path: str) -> pd.DataFrame:
    """
    Universal Canadian Bank Statement Parser
    Supports: CIBC, TD, RBC, BMO, Scotiabank, and most e-statements
    """
    all_rows = []
    current_year = datetime.now().year
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if not text:
                    continue
                
                lines = text.split("\n")
                lines = [re.sub(r"\s{2,}", " ", ln).strip() for ln in lines]
                
                # Detect where transactions start
                table_started = False
                
                for line in lines:
                    # Skip empty lines
                    if not line:
                        continue
                    
                    # Detect table start
                    if ("transaction" in line.lower() and "details" in line.lower()) or \
                       ("date" in line.lower() and "description" in line.lower()):
                        table_started = True
                        continue
                    
                    if not table_started:
                        continue
                    
                    # Match common Canadian bank formats:
                    # Format: Month Day Description Amount Balance
                    # Example: Mar 6 Starbucks 4.50 892.10
                    pattern = r"^(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+(\d{1,2})\s+(.*?)\s+([-]?\d{1,3}(?:,\d{3})*(?:\.\d{2})?)\s*(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)?$"
                    m = re.match(pattern, line)
                    
                    if not m:
                        continue
                    
                    month, day, desc, amount_str, _balance = m.groups()
                    
                    # Parse amount
                    try:
                        amount = float(amount_str.replace(",", ""))
                    except ValueError:
                        continue
                    
                    # Determine if withdrawal or deposit
                    # Negative amounts or amounts preceded by - are withdrawals
                    is_withdrawal = amount < 0 or "-" in amount_str
                    
                    # Special case: e-transfers and deposits are usually positive
                    desc_lower = desc.lower()
                    if any(keyword in desc_lower for keyword in ["e-transfer", "deposit", "payroll", "direct dep"]):
                        is_withdrawal = False
                        amount = abs(amount)
                    
                    # Clean merchant name
                    merchant = clean_merchant(desc)
                    
                    # Create transaction record
                    row = {
                        "date": pd.to_datetime(f"{month} {day} {current_year}", errors="coerce"),
                        "description": merchant,
                        "withdrawal": abs(amount) if is_withdrawal else 0.0,
                        "deposit": abs(amount) if not is_withdrawal else 0.0,
                        "category": None  # Will be filled by AI
                    }
                    
                    all_rows.append(row)
        
    except Exception as e:
        print(f"Error extracting PDF: {e}")
        return pd.DataFrame()
    
    # Create DataFrame
    df = pd.DataFrame(all_rows)
    
    if df.empty:
        return df
    
    # Sort by date
    df = df.sort_values(by="date", ascending=False).reset_index(drop=True)
    
    # ---- AI categorization with fallback ----
    try:
        ai_input = df[["description"]].to_dict(orient="records")
        ai_result = categorize_transactions_gemini(ai_input)
        
        # Apply AI categories
        df["category"] = [x.get("category", None) for x in ai_result]
        
        # Fill any missing categories with keyword fallback
        df["category"] = df.apply(
            lambda r: simple_keyword_category(r["description"]) 
            if pd.isna(r["category"]) or r["category"] is None 
            else r["category"],
            axis=1
        )
    except Exception as e:
        print(f"AI categorization failed: {e}. Using keyword fallback.")
        df["category"] = df["description"].apply(simple_keyword_category)
    
    return df