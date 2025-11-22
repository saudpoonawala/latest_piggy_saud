# components/charts.py - Chart components using Altair

import pandas as pd
import altair as alt
import streamlit as st


def bar_spending_by_category(
    df: pd.DataFrame, 
    category_col: str, 
    amount_col: str, 
    title: str = "Spending by Category"
):
    """
    Create a bar chart showing spending by category
    
    Args:
        df: DataFrame with category and amount columns
        category_col: Name of the category column
        amount_col: Name of the amount column
        title: Chart title
    """
    if df.empty:
        st.info("📊 No category data available.")
        return
    
    # Sort by amount descending
    df = df.sort_values(by=amount_col, ascending=False)
    
    chart = (
        alt.Chart(df)
        .mark_bar()
        .encode(
            x=alt.X(
                f"{category_col}:N", 
                title="Category", 
                sort="-y",
                axis=alt.Axis(labelAngle=-45)
            ),
            y=alt.Y(
                f"{amount_col}:Q", 
                title="Amount ($)"
            ),
            tooltip=[
                alt.Tooltip(f"{category_col}:N", title="Category"),
                alt.Tooltip(f"{amount_col}:Q", title="Amount", format="$,.2f")
            ],
            color=alt.Color(
                f"{category_col}:N", 
                legend=None,
                scale=alt.Scale(scheme="category20")
            )
        )
        .properties(
            title=title,
            width="container",
            height=320,
        )
        .configure_axis(
            labelFontSize=11,
            titleFontSize=13
        )
        .configure_title(
            fontSize=16,
            anchor="start"
        )
    )
    
    st.altair_chart(chart, use_container_width=True)


def line_trend(
    df: pd.DataFrame, 
    date_col: str, 
    value_col: str, 
    title: str = "Spending Trend Over Time"
):
    """
    Create a line chart showing trends over time
    
    Args:
        df: DataFrame with date and value columns
        date_col: Name of the date column
        value_col: Name of the value column
        title: Chart title
    """
    if df.empty:
        st.info("📈 Not enough data for trend analysis.")
        return
    
    # Ensure date column is datetime
    df = df.copy()
    df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
    
    # Remove rows with invalid dates
    df = df.dropna(subset=[date_col])
    
    if df.empty:
        st.info("📈 No valid dates for trend analysis.")
        return
    
    # Sort by date
    df = df.sort_values(by=date_col)
    
    # Create line chart
    line = (
        alt.Chart(df)
        .mark_line(
            point=alt.OverlayMarkDef(filled=True, size=80),
            color="#3498db"
        )
        .encode(
            x=alt.X(
                f"{date_col}:T", 
                title="Date",
                axis=alt.Axis(format="%b %Y")
            ),
            y=alt.Y(
                f"{value_col}:Q", 
                title="Amount ($)",
                scale=alt.Scale(zero=False)
            ),
            tooltip=[
                alt.Tooltip(f"{date_col}:T", title="Date", format="%B %Y"),
                alt.Tooltip(f"{value_col}:Q", title="Amount", format="$,.2f"),
            ],
        )
    )
    
    # Add area under the line
    area = (
        alt.Chart(df)
        .mark_area(opacity=0.3, color="#3498db")
        .encode(
            x=f"{date_col}:T",
            y=f"{value_col}:Q"
        )
    )
    
    # Combine line and area
    chart = (line + area).properties(
        title=title,
        width="container",
        height=320,
    ).configure_axis(
        labelFontSize=11,
        titleFontSize=13
    ).configure_title(
        fontSize=16,
        anchor="start"
    )
    
    st.altair_chart(chart, use_container_width=True)


def pie_category_breakdown(
    df: pd.DataFrame, 
    category_col: str, 
    amount_col: str, 
    title: str = "Category Breakdown"
):
    """
    Create a pie chart showing category breakdown
    
    Args:
        df: DataFrame with category and amount columns
        category_col: Name of the category column
        amount_col: Name of the amount column
        title: Chart title
    """
    if df.empty:
        st.info("📊 No category breakdown available.")
        return
    
    # Calculate percentages
    total = df[amount_col].sum()
    df = df.copy()
    df["percentage"] = (df[amount_col] / total * 100).round(1)
    
    chart = (
        alt.Chart(df)
        .mark_arc(innerRadius=50, outerRadius=120)
        .encode(
            theta=alt.Theta(
                f"{amount_col}:Q",
                stack=True
            ),
            color=alt.Color(
                f"{category_col}:N", 
                title="Category",
                scale=alt.Scale(scheme="category20")
            ),
            tooltip=[
                alt.Tooltip(f"{category_col}:N", title="Category"),
                alt.Tooltip(f"{amount_col}:Q", title="Amount", format="$,.2f"),
                alt.Tooltip("percentage:Q", title="Percentage", format=".1f")
            ],
        )
        .properties(
            title=title,
            width="container",
            height=320,
        )
        .configure_title(
            fontSize=16,
            anchor="start"
        )
        .configure_legend(
            labelFontSize=11,
            titleFontSize=13
        )
    )
    
    st.altair_chart(chart, use_container_width=True)


def spending_heatmap(
    df: pd.DataFrame,
    date_col: str,
    amount_col: str,
    title: str = "Spending Heatmap"
):
    """
    Create a calendar heatmap of spending
    
    Args:
        df: DataFrame with date and amount columns
        date_col: Name of the date column
        amount_col: Name of the amount column
        title: Chart title
    """
    if df.empty:
        st.info("📅 Not enough data for heatmap.")
        return
    
    df = df.copy()
    df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
    df = df.dropna(subset=[date_col])
    
    if df.empty:
        st.info("📅 No valid dates for heatmap.")
        return
    
    # Extract day of week and week number
    df["day_of_week"] = df[date_col].dt.day_name()
    df["week"] = df[date_col].dt.isocalendar().week
    
    # Aggregate by day and week
    heatmap_data = (
        df.groupby(["week", "day_of_week"])[amount_col]
        .sum()
        .reset_index()
    )
    
    # Define day order
    day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    
    chart = (
        alt.Chart(heatmap_data)
        .mark_rect()
        .encode(
            x=alt.X("week:O", title="Week of Year"),
            y=alt.Y(
                "day_of_week:N", 
                title="Day of Week",
                sort=day_order
            ),
            color=alt.Color(
                f"{amount_col}:Q",
                title="Amount ($)",
                scale=alt.Scale(scheme="blues")
            ),
            tooltip=[
                alt.Tooltip("week:O", title="Week"),
                alt.Tooltip("day_of_week:N", title="Day"),
                alt.Tooltip(f"{amount_col}:Q", title="Amount", format="$,.2f")
            ]
        )
        .properties(
            title=title,
            width="container",
            height=320
        )
        .configure_title(
            fontSize=16,
            anchor="start"
        )
    )
    
    st.altair_chart(chart, use_container_width=True)


def comparison_bar_chart(
    df: pd.DataFrame,
    category_col: str,
    value_col: str,
    group_col: str,
    title: str = "Comparison Chart"
):
    """
    Create a grouped bar chart for comparison
    
    Args:
        df: DataFrame with category, value, and group columns
        category_col: Name of the category column
        value_col: Name of the value column
        group_col: Name of the grouping column
        title: Chart title
    """
    if df.empty:
        st.info("📊 No data available for comparison.")
        return
    
    chart = (
        alt.Chart(df)
        .mark_bar()
        .encode(
            x=alt.X(f"{category_col}:N", title="Category"),
            y=alt.Y(f"{value_col}:Q", title="Amount ($)"),
            color=alt.Color(f"{group_col}:N", title="Period"),
            xOffset=f"{group_col}:N",
            tooltip=[
                alt.Tooltip(f"{category_col}:N", title="Category"),
                alt.Tooltip(f"{group_col}:N", title="Period"),
                alt.Tooltip(f"{value_col}:Q", title="Amount", format="$,.2f")
            ]
        )
        .properties(
            title=title,
            width="container",
            height=320
        )
        .configure_axis(
            labelFontSize=11,
            titleFontSize=13
        )
        .configure_title(
            fontSize=16,
            anchor="start"
        )
    )
    
    st.altair_chart(chart, use_container_width=True)


def monthly_summary_bars(
    df: pd.DataFrame,
    date_col: str,
    income_col: str,
    expense_col: str,
    title: str = "Monthly Income vs Expenses"
):
    """
    Create a bar chart comparing income and expenses by month
    
    Args:
        df: DataFrame with date, income, and expense columns
        date_col: Name of the date column
        income_col: Name of the income column
        expense_col: Name of the expense column
        title: Chart title
    """
    if df.empty:
        st.info("📊 No data available.")
        return
    
    df = df.copy()
    df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
    df = df.dropna(subset=[date_col])
    
    if df.empty:
        st.info("📊 No valid dates available.")
        return
    
    # Group by month
    df["month"] = df[date_col].dt.to_period("M").astype(str)
    monthly = df.groupby("month").agg({
        income_col: "sum",
        expense_col: "sum"
    }).reset_index()
    
    # Reshape for Altair
    melted = monthly.melt(
        id_vars="month",
        value_vars=[income_col, expense_col],
        var_name="type",
        value_name="amount"
    )
    
    chart = (
        alt.Chart(melted)
        .mark_bar()
        .encode(
            x=alt.X("month:N", title="Month"),
            y=alt.Y("amount:Q", title="Amount ($)"),
            color=alt.Color(
                "type:N",
                title="Type",
                scale=alt.Scale(
                    domain=[income_col, expense_col],
                    range=["#27ae60", "#e74c3c"]
                )
            ),
            xOffset="type:N",
            tooltip=[
                alt.Tooltip("month:N", title="Month"),
                alt.Tooltip("type:N", title="Type"),
                alt.Tooltip("amount:Q", title="Amount", format="$,.2f")
            ]
        )
        .properties(
            title=title,
            width="container",
            height=320
        )
        .configure_axis(
            labelFontSize=11,
            titleFontSize=13
        )
        .configure_title(
            fontSize=16,
            anchor="start"
        )
    )
    
    st.altair_chart(chart, use_container_width=True)