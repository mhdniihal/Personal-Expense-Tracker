
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from datetime import datetime
from config import APP_NAME, APP_ICON, CURRENCY

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title=APP_NAME,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

.stApp {
    background-color: #0E1117;
    color: #F1F5F9;
}

[data-testid="stSidebar"] {
    background-color: #151B27;
    border-right: 1px solid #273449;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

h1, h2, h3 {
    color: #F8FAFC;
}

.metric-card {
    background: linear-gradient(135deg, #1B2638, #172033);
    border: 1px solid #2B3B52;
    border-radius: 14px;
    padding: 22px;
    min-height: 135px;
}

.metric-label {
    color: #94A3B8;
    font-size: 14px;
}

.metric-value {
    color: #F8FAFC;
    font-size: 27px;
    font-weight: 700;
    margin-top: 10px;
}

.metric-change {
    color: #34D399;
    font-size: 12px;
    margin-top: 8px;
}

.section-title {
    font-size: 19px;
    font-weight: 600;
    margin-top: 20px;
    margin-bottom: 15px;
}

div[data-testid="stMetric"] {
    background: #192437;
    border: 1px solid #2B3B52;
    padding: 15px;
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.markdown("# 💰 FinTrack AI")
    st.caption("Personal Finance Intelligence")

    st.divider()

    st.markdown("### Navigation")

    st.page_link("app.py", label="Dashboard", icon="🏠")
    st.page_link("pages/02_Transactions.py",
                 label="Transactions", icon="💳")
    st.page_link("pages/03_Budget_Planner.py",
                 label="Budget Planner", icon="🎯")
    st.page_link("pages/04_Analytics.py",
                 label="Analytics", icon="📊")
    st.page_link("pages/05_AI_Insights.py",
                 label="AI Insights", icon="✨")

    st.divider()

    st.markdown("### Account")
    st.caption("Personal Finance Manager")
    st.caption("Version 1.0.0")


# ---------------- HEADER ----------------

col1, col2 = st.columns([3, 1])

with col1:
    st.title("Financial Overview")
    st.caption(
        f"Welcome back! Here's your financial summary for "
        f"{datetime.now().strftime('%B %Y')}."
    )

with col2:
    st.markdown(
        f"<div style='text-align:right;color:#94A3B8;'>"
        f"{datetime.now().strftime('%A, %d %B %Y')}"
        f"</div>",
        unsafe_allow_html=True
    )

st.divider()


# ---------------- SAMPLE DATA ----------------

transactions = pd.DataFrame([
    ["Salary", 35000, "Income", "Salary", "2026-12-01"],
    ["Freelance Project", 8000, "Income", "Freelance", "2026-12-03"],
    ["Groceries", 2500, "Expense", "Food", "2026-12-02"],
    ["Electricity Bill", 1200, "Expense", "Bills", "2026-12-04"],
    ["Shopping", 3000, "Expense", "Shopping", "2026-12-05"],
    ["Fuel", 1500, "Expense", "Transport", "2026-12-05"],
    ["Movie", 500, "Expense", "Entertainment", "2026-12-05"],
], columns=[
    "Title", "Amount", "Type", "Category", "Date"
])

income = transactions[
    transactions["Type"] == "Income"
]["Amount"].sum()

expenses = transactions[
    transactions["Type"] == "Expense"
]["Amount"].sum()

balance = income - expenses

savings_rate = (
    (balance / income) * 100 if income > 0 else 0
)


# ---------------- METRIC CARDS ----------------

st.markdown("### Your Financial Position")

c1, c2, c3, c4 = st.columns(4)

def metric_card(container, label, value, change):
    container.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-change">{change}</div>
    </div>
    """, unsafe_allow_html=True)


metric_card(c1, "Total Balance",
            f"{CURRENCY}{balance:,.0f}", "Available balance")

metric_card(c2, "Total Income",
            f"{CURRENCY}{income:,.0f}", "Recorded income")

metric_card(c3, "Total Expenses",
            f"{CURRENCY}{expenses:,.0f}", "Recorded spending")

metric_card(c4, "Savings Rate",
            f"{savings_rate:.1f}%", "Income saved")


# ---------------- CHARTS ----------------

st.markdown("### Financial Analytics")

left, right = st.columns(2)

with left:

    st.markdown("#### Income vs Expenses")

    chart_data = pd.DataFrame({
        "Type": ["Income", "Expenses"],
        "Amount": [income, expenses]
    })

    fig = px.bar(
        chart_data,
        x="Type",
        y="Amount",
        color="Type",
        color_discrete_map={
            "Income": "#34D399",
            "Expenses": "#F87171"
        },
        template="plotly_dark"
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        margin=dict(l=10, r=10, t=20, b=10)
    )

    st.plotly_chart(fig, use_container_width=True)


with right:

    st.markdown("#### Expense Breakdown")

    expense_data = transactions[
        transactions["Type"] == "Expense"
    ].groupby("Category")["Amount"].sum().reset_index()

    fig2 = px.pie(
        expense_data,
        names="Category",
        values="Amount",
        hole=0.65,
        template="plotly_dark"
    )

    fig2.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=20, b=10)
    )

    st.plotly_chart(fig2, use_container_width=True)


# ---------------- RECENT TRANSACTIONS ----------------

st.markdown("### Recent Transactions")

recent = transactions.copy()

recent["Amount"] = recent.apply(
    lambda row: (
        f"+ {CURRENCY}{row['Amount']:,.2f}"
        if row["Type"] == "Income"
        else f"- {CURRENCY}{row['Amount']:,.2f}"
    ),
    axis=1
)

st.dataframe(
    recent.sort_values("Date", ascending=False),
    use_container_width=True,
    hide_index=True
)


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "FinTrack AI | Smart Personal Finance Management"
    " | Demo data – not actual financial records"
)
