
import streamlit as st
import pandas as pd
import plotly.express as px

from datetime import date, timedelta
from database.db import initialize_database, get_transactions


# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Financial Analytics | FinTrack AI",
    page_icon="📊",
    layout="wide"
)

initialize_database()

st.title("📊 Financial Analytics")
st.caption(
    "Understand your financial behavior through "
    "interactive analytics and reports."
)

st.divider()


# ---------------- LOAD DATA ----------------

records = get_transactions()

if not records:

    st.warning(
        "No transaction data available. "
        "Add transactions to generate financial analytics."
    )

    st.stop()


df = pd.DataFrame(records)

df["transaction_date"] = pd.to_datetime(
    df["transaction_date"],
    errors="coerce"
)

df["amount"] = pd.to_numeric(
    df["amount"],
    errors="coerce"
)

df = df.dropna(
    subset=["transaction_date", "amount"]
)

if df.empty:
    st.info("No valid transaction records found.")
    st.stop()


# ---------------- DATE FILTER ----------------

st.subheader("📅 Analysis Period")

min_date = df["transaction_date"].min().date()
max_date = df["transaction_date"].max().date()

col1, col2 = st.columns(2)

with col1:
    start_date = st.date_input(
        "Start Date",
        value=max(min_date, max_date - timedelta(days=365)),
        min_value=min_date,
        max_value=max_date
    )

with col2:
    end_date = st.date_input(
        "End Date",
        value=max_date,
        min_value=min_date,
        max_value=max_date
    )


if start_date > end_date:
    st.error("Start date cannot be after end date.")
    st.stop()


filtered = df[
    (df["transaction_date"].dt.date >= start_date) &
    (df["transaction_date"].dt.date <= end_date)
].copy()


if filtered.empty:
    st.warning("No transactions found in this date range.")
    st.stop()


# ---------------- FINANCIAL CALCULATIONS ----------------

income = filtered.loc[
    filtered["type"] == "Income", "amount"
].sum()

expenses = filtered.loc[
    filtered["type"] == "Expense", "amount"
].sum()

balance = income - expenses

savings_rate = (
    balance / income * 100
    if income > 0 else 0
)


# ---------------- KPI CARDS ----------------

st.subheader("💰 Financial Performance")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Total Income",
    f"₹{income:,.2f}"
)

c2.metric(
    "Total Expenses",
    f"₹{expenses:,.2f}"
)

c3.metric(
    "Net Savings",
    f"₹{balance:,.2f}"
)

c4.metric(
    "Savings Rate",
    f"{savings_rate:.1f}%"
)

st.divider()


# ---------------- MONTHLY ANALYSIS ----------------

st.subheader("📈 Monthly Income vs Expenses")

monthly = filtered.copy()

monthly["Month"] = (
    monthly["transaction_date"].dt.to_period("M")
    .astype(str)
)

monthly_summary = (
    monthly.groupby(["Month", "type"])["amount"]
    .sum()
    .unstack(fill_value=0)
)

for col in ["Income", "Expense"]:
    if col not in monthly_summary.columns:
        monthly_summary[col] = 0

monthly_summary = monthly_summary[
    ["Income", "Expense"]
]

monthly_summary["Net Savings"] = (
    monthly_summary["Income"] -
    monthly_summary["Expense"]
)

monthly_summary = monthly_summary.sort_index()

st.line_chart(
    monthly_summary[["Income", "Expense"]],
    use_container_width=True
)

st.caption("Monthly financial performance based on recorded transactions.")

st.divider()


# ---------------- CATEGORY ANALYSIS ----------------

st.subheader("🍩 Expense Category Analysis")

expense_data = filtered[
    filtered["type"] == "Expense"
]

if not expense_data.empty:

    category_summary = (
        expense_data.groupby("category")["amount"]
        .sum()
        .reset_index()
        .sort_values("amount", ascending=False)
    )

    left, right = st.columns(2)

    with left:

        fig = px.pie(
            category_summary,
            names="category",
            values="amount",
            hole=0.55,
            title="Expense Distribution",
            color_discrete_sequence=px.colors.qualitative.Set2
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with right:

        fig2 = px.bar(
            category_summary,
            x="category",
            y="amount",
            title="Spending by Category",
            color="amount",
            color_continuous_scale="Blues"
        )

        fig2.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis_title="Category",
            yaxis_title="Amount (₹)"
        )

        st.plotly_chart(
            fig2,
            use_container_width=True
        )

else:

    st.info("No expenses available for category analysis.")


st.divider()


# ---------------- TOP EXPENSE CATEGORIES ----------------

st.subheader("🏆 Highest Spending Categories")

if not expense_data.empty:

    top_categories = (
        expense_data.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
        .head(5)
    )

    for i, (category, amount) in enumerate(
        top_categories.items(), start=1
    ):

        st.write(
            f"**{i}. {category}** — ₹{amount:,.2f}"
        )

else:

    st.info("No expense records available.")


st.divider()


# ---------------- SAVINGS ANALYSIS ----------------

st.subheader("💎 Monthly Savings Analysis")

if not monthly_summary.empty:

    st.bar_chart(
        monthly_summary["Net Savings"],
        use_container_width=True
    )

    best_month = monthly_summary[
        "Net Savings"
    ].idxmax()

    highest_saving = monthly_summary.loc[
        best_month, "Net Savings"
    ]

    col1, col2 = st.columns(2)

    col1.metric(
        "Best Savings Month",
        best_month
    )

    col2.metric(
        "Highest Monthly Net Savings",
        f"₹{highest_saving:,.2f}"
    )


st.divider()


# ---------------- DETAILED REPORT ----------------

st.subheader("📋 Detailed Financial Report")

report = monthly_summary.reset_index()

report = report.rename(columns={
    "Income": "Total Income",
    "Expense": "Total Expenses",
    "Net Savings": "Net Savings"
})

st.dataframe(
    report,
    use_container_width=True,
    hide_index=True
)


# ---------------- EXPORT REPORT ----------------

csv = report.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇️ Download Financial Report",
    data=csv,
    file_name="FinTrack_Financial_Report.csv",
    mime="text/csv"
)


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "FinTrack AI | Advanced Financial Analytics"
)
