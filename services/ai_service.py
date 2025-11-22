# services/ai_service.py - AI-powered features using Google Gemini

import google.generativeai as genai
import pandas as pd
import os
import json
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load Gemini API key
API_KEY = os.getenv("GEMINI_API_KEY")

if API_KEY:
    genai.configure(api_key=API_KEY)
    logger.info("✅ Gemini API configured successfully")
else:
    logger.warning("⚠️ GEMINI_API_KEY not found in environment variables")

MODEL_NAME = "gemini-1.5-flash"


def categorize_transactions_gemini(transactions: list) -> list:
    """
    Categorize a list of transactions using Gemini AI
    
    Args:
        transactions: List of dicts with 'description' field
        
    Returns:
        List of dicts with 'description' and 'category' fields
    """
    if not API_KEY:
        logger.warning("API key not available, using fallback categorization")
        return [
            {"description": t["description"], "category": "Miscellaneous"} 
            for t in transactions
        ]
    
    try:
        model = genai.GenerativeModel(MODEL_NAME)
        
        # Prepare prompt
        prompt = """
You are a financial categorization system for a Canadian personal finance app.

Categorize each transaction using ONLY these categories (pick the most appropriate):
- Groceries
- Dining (restaurants, fast food, coffee shops)
- Shopping (retail, online purchases, clothing)
- Transportation (gas, transit, ride-sharing, parking)
- Rent
- Bills & Utilities (phone, internet, hydro, gas)
- Entertainment (movies, streaming, events, hobbies)
- Subscriptions (recurring services like Netflix, Spotify)
- Cash Withdrawal
- Income (salary, e-transfers received)
- Transfer (between accounts)
- Fees & Charges (bank fees, service charges)
- Healthcare (pharmacy, medical)
- Education
- Miscellaneous (anything else)

IMPORTANT: Return ONLY valid JSON with no extra text, markdown, or formatting.

Format:
[
  {"description": "...", "category": "..."},
  ...
]

Transactions:
{}
""".format(json.dumps(transactions, indent=2))
        
        # Generate response
        response = model.generate_content(prompt)
        
        # Parse JSON response
        try:
            # Clean response text
            response_text = response.text.strip()
            
            # Remove markdown code blocks if present
            if response_text.startswith("```"):
                response_text = response_text.split("```")[1]
                if response_text.startswith("json"):
                    response_text = response_text[4:]
            
            result = json.loads(response_text)
            
            logger.info(f"✅ Successfully categorized {len(result)} transactions")
            return result
            
        except json.JSONDecodeError as e:
            logger.error(f"❌ JSON parsing error: {e}")
            logger.error(f"Response text: {response.text}")
            # Fallback to miscellaneous
            return [
                {"description": t["description"], "category": "Miscellaneous"} 
                for t in transactions
            ]
    
    except Exception as e:
        logger.error(f"❌ Gemini API error: {e}")
        # Fallback to miscellaneous
        return [
            {"description": t["description"], "category": "Miscellaneous"} 
            for t in transactions
        ]


def generate_recommendation(
    spending_summary: dict, 
    goals_summary: dict
) -> str:
    """
    Generate personalized financial recommendations using Gemini AI
    
    Args:
        spending_summary: Dict of category -> amount spent
        goals_summary: Dict of goal name -> target amount
        
    Returns:
        String with personalized financial advice
    """
    if not API_KEY:
        return (
            "💡 AI recommendations are currently unavailable. "
            "Please set your GEMINI_API_KEY environment variable."
        )
    
    try:
        model = genai.GenerativeModel(MODEL_NAME)
        
        # Calculate total spending
        total_spent = sum(spending_summary.values())
        total_goals = sum(goals_summary.values())
        
        # Find top spending categories
        sorted_spending = sorted(
            spending_summary.items(), 
            key=lambda x: x[1], 
            reverse=True
        )
        top_3_categories = sorted_spending[:3] if len(sorted_spending) >= 3 else sorted_spending
        
        prompt = f"""
You are Piggy, a friendly and helpful personal finance assistant for Canadians.

Based on the user's financial data, provide ONE concise, actionable recommendation.

User's Financial Summary:
- Total Spending: ${total_spent:,.2f}
- Savings Goals Total: ${total_goals:,.2f}
- Top Spending Categories: {dict(top_3_categories)}

All Spending by Category:
{json.dumps(spending_summary, indent=2)}

Savings Goals:
{json.dumps(goals_summary, indent=2)}

Guidelines:
1. Keep it under 150 words
2. Be specific and actionable
3. Use a friendly, encouraging tone
4. Focus on the most impactful insight
5. Use emojis sparingly (1-2 max)
6. Don't mention data being limited
7. Provide ONE clear action the user can take

Start directly with your recommendation (no "Based on your data..." preamble).
"""
        
        response = model.generate_content(prompt)
        advice = response.text.strip()
        
        logger.info("✅ Generated financial recommendation")
        return advice
        
    except Exception as e:
        logger.error(f"❌ Error generating recommendation: {e}")
        return (
            "💡 I couldn't generate a personalized recommendation right now. "
            "Review your spending categories and consider setting aside 20% "
            "of your income for savings goals."
        )


def analyze_spending_trends(transactions_df: pd.DataFrame) -> dict:
    """
    Analyze spending trends and patterns
    
    Args:
        transactions_df: DataFrame with transaction data
        
    Returns:
        Dict with trend analysis
    """
    if not API_KEY or transactions_df.empty:
        return {
            "trend": "No data available",
            "insights": []
        }
    
    try:
        # Group by month and category
        transactions_df["month"] = pd.to_datetime(
            transactions_df["date"], 
            errors="coerce"
        ).dt.to_period("M")
        
        monthly_spending = (
            transactions_df.groupby(["month", "category"])["withdrawal"]
            .sum()
            .reset_index()
        )
        
        # Convert to dict for prompt
        data_summary = monthly_spending.to_dict(orient="records")
        
        model = genai.GenerativeModel(MODEL_NAME)
        
        prompt = f"""
Analyze these spending trends and provide 3 key insights:

Monthly Spending Data:
{json.dumps(data_summary[:50], indent=2)}  # Limit to 50 records

Provide:
1. Overall trend (increasing/decreasing/stable)
2. Seasonal patterns
3. Categories with biggest changes

Format as JSON:
{{
  "trend": "increasing/decreasing/stable",
  "insights": ["insight 1", "insight 2", "insight 3"]
}}
"""
        
        response = model.generate_content(prompt)
        
        # Parse response
        response_text = response.text.strip()
        if response_text.startswith("```"):
            response_text = response_text.split("```")[1]
            if response_text.startswith("json"):
                response_text = response_text[4:]
        
        result = json.loads(response_text)
        logger.info("✅ Analyzed spending trends")
        return result
        
    except Exception as e:
        logger.error(f"❌ Error analyzing trends: {e}")
        return {
            "trend": "Unable to analyze",
            "insights": ["Analysis temporarily unavailable"]
        }


def predict_future_expenses(transactions_df: pd.DataFrame, months: int = 3) -> dict:
    """
    Predict future expenses based on historical data
    
    Args:
        transactions_df: DataFrame with transaction data
        months: Number of months to predict
        
    Returns:
        Dict with predictions by category
    """
    if not API_KEY or transactions_df.empty:
        return {}
    
    try:
        # Calculate average monthly spending by category
        transactions_df["month"] = pd.to_datetime(
            transactions_df["date"],
            errors="coerce"
        ).dt.to_period("M")
        
        avg_spending = (
            transactions_df.groupby("category")["withdrawal"]
            .mean()
            .to_dict()
        )
        
        # Simple prediction: average * months
        predictions = {
            category: round(amount * months, 2)
            for category, amount in avg_spending.items()
        }
        
        logger.info(f"✅ Predicted expenses for next {months} months")
        return predictions
        
    except Exception as e:
        logger.error(f"❌ Error predicting expenses: {e}")
        return {}


def get_budget_suggestions(
    income: float,
    current_spending: dict
) -> dict:
    """
    Get budget suggestions based on income and spending
    
    Args:
        income: Monthly income
        current_spending: Dict of category -> amount
        
    Returns:
        Dict with suggested budgets by category
    """
    if not API_KEY:
        return {}
    
    try:
        model = genai.GenerativeModel(MODEL_NAME)
        
        prompt = f"""
Based on a monthly income of ${income:,.2f} and current spending patterns,
suggest reasonable budget allocations.

Current Spending:
{json.dumps(current_spending, indent=2)}

Use the 50/30/20 rule as a guideline:
- 50% needs (rent, bills, groceries, transportation)
- 30% wants (dining, entertainment, shopping)
- 20% savings/goals

Return JSON with suggested monthly budgets:
{{
  "category_name": suggested_amount,
  ...
}}
"""
        
        response = model.generate_content(prompt)
        
        # Parse response
        response_text = response.text.strip()
        if response_text.startswith("```"):
            response_text = response_text.split("```")[1]
            if response_text.startswith("json"):
                response_text = response_text[4:]
        
        suggestions = json.loads(response_text)
        logger.info("✅ Generated budget suggestions")
        return suggestions
        
    except Exception as e:
        logger.error(f"❌ Error generating budget suggestions: {e}")
        return {}