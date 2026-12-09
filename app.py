
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from database.db import initialize_database, get_transactions

from datetime import datetime
from config import APP_NAME, APP_ICON, CURRENCY

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title=APP_NAME,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)
initialize_database()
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
    st.page_link("pages/Transactions.py",
                 label="Transactions", icon="💳")
    st.page_link("pages/Budget_Planner.py",
                 label="Budget Planner", icon="🎯")
    st.page_link("pages/Analytics.py",
                 label="Analytics", icon="📊")
    st.page_link("pages/AI_Insights.py",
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



# ---------------- DATABASE DATA ----------------

records = get_transactions()

transactions = pd.DataFrame(records)

if not transactions.empty:
    transactions = transactions.rename(columns={
        "title": "Title",
        "amount": "Amount",
        "type": "Type",
        "category": "Category",
        "transaction_date": "Date",
        "id": "ID",
        "notes": "Notes"
    })
    transactions["Amount"] = pd.to_numeric(
        transactions["Amount"],
        errors="coerce"
    ).fillna(0)

    transactions["Date"] = pd.to_datetime(
        transactions["Date"],
        errors="coerce"
    )
else:
    transactions = pd.DataFrame(columns=[
        "ID", "Title", "Amount", "Type",
        "Category", "Date", "Notes"
    ])

income = transactions.loc[
    transactions["Type"] == "Income", "Amount"
].sum()

expenses = transactions.loc[
    transactions["Type"] == "Expense", "Amount"
].sum()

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

    st.plotly_chart(fig, width="stretch")


with right:

    st.markdown("#### Expense Breakdown")

    expense_data = transactions[
        transactions["Type"] == "Expense"
    ].groupby("Category")["Amount"].sum().reset_index()

    if not expense_data.empty:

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

        st.plotly_chart(fig2, width="stretch")

    else:

        st.info("No expense data available yet.")


# ---------------- MONTHLY PERFORMANCE ----------------

st.markdown("### 📈 Monthly Performance")

if not transactions.empty:

    monthly_data = transactions.copy()

    monthly_data = monthly_data.dropna(
        subset=["Date"]
    )

    monthly_data["Month"] = (
        monthly_data["Date"].dt.to_period("M").astype(str)
    )

    monthly_summary = (
        monthly_data.groupby(["Month", "Type"])["Amount"]
        .sum()
        .unstack(fill_value=0)
    )

    for col in ["Income", "Expense"]:
        if col not in monthly_summary.columns:
            monthly_summary[col] = 0

    monthly_summary["Savings"] = (
        monthly_summary["Income"] -
        monthly_summary["Expense"]
    )

    fig3 = px.line(
        monthly_summary.reset_index(),
        x="Month",
        y=["Income", "Expense", "Savings"],
        markers=True,
        template="plotly_dark",
        title="Monthly Financial Trends"
    )

    fig3.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hovermode="x unified"
    )

    st.plotly_chart(
        fig3,
        use_container_width=True
    )

else:

    st.info("Add transactions to view monthly performance.")


# ---------------- RECENT TRANSACTIONS ----------------

st.markdown("### Recent Transactions")

if not transactions.empty:

    recent = transactions.copy()

    recent["Amount"] = recent.apply(
        lambda row: (
            f"+ ₹{row['Amount']:,.2f}"
            if row["Type"] == "Income"
            else f"- ₹{row['Amount']:,.2f}"
        ),
        axis=1
    )

    recent = recent.sort_values(
        "Date", ascending=False
    ).head(10)

    st.dataframe(
        recent[[
            "Title", "Amount", "Type",
            "Category", "Date"
        ]],
        width="stretch",
        hide_index=True
    )

else:
    st.info(
        "No transactions found. "
        "Start by adding your first transaction!"
    )



# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "FinTrack AI | Smart Personal Finance Management"
    " | Intelligent Personal Finance Management"
)
