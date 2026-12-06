
import streamlit as st
import pandas as pd

from datetime import date, datetime

from database.db import (
    initialize_database,
    get_budgets,
    add_or_update_budget,
    delete_budget,
    get_transactions,
    get_categories
)


# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Budget Planner | FinTrack AI",
    page_icon="🎯",
    layout="wide"
)

initialize_database()

CURRENCY = "₹"


# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

.budget-card {
    background: linear-gradient(135deg, #19283B, #172033);
    border: 1px solid #30435B;
    border-radius: 14px;
    padding: 20px;
    margin-bottom: 12px;
}

.budget-title {
    font-size: 17px;
    font-weight: 600;
    color: #F8FAFC;
}

.budget-amount {
    font-size: 24px;
    font-weight: 700;
    color: #F8FAFC;
    margin-top: 8px;
}

.budget-caption {
    font-size: 12px;
    color: #94A3B8;
}

</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------

st.title("🎯 Budget Planner")

st.caption(
    "Plan your spending, monitor your limits "
    "and improve your financial habits."
)

st.divider()


# ---------------- MONTH SELECTION ----------------

today = date.today()

month_options = []

for i in range(12):
    month_date = (
        today.replace(day=1)
        - pd.DateOffset(months=i)
    )

    month_options.append(
        month_date.strftime("%Y-%m")
    )

selected_month = st.selectbox(
    "Select Budget Month",
    month_options,
    format_func=lambda x: datetime.strptime(
        x, "%Y-%m"
    ).strftime("%B %Y")
)

st.divider()


# ---------------- LOAD DATA ----------------

def get_monthly_spending(month):

    records = get_transactions()

    if not records:
        return {}

    df = pd.DataFrame(records)

    df["transaction_date"] = pd.to_datetime(
        df["transaction_date"],
        errors="coerce"
    )

    df = df[
        (df["type"] == "Expense") &
        (df["transaction_date"].dt.strftime("%Y-%m") == month)
    ]

    spending = df.groupby("category")["amount"].sum()

    return spending.to_dict()


budgets = get_budgets(selected_month)
spending = get_monthly_spending(selected_month)


# ---------------- SUMMARY ----------------

total_budget = sum(
    item["monthly_limit"] for item in budgets
)

total_spent = sum(
    spending.get(item["category"], 0)
    for item in budgets
)

remaining = total_budget - total_spent

usage = (
    total_spent / total_budget * 100
    if total_budget > 0 else 0
)

st.subheader("📊 Monthly Budget Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Total Budget",
    f"{CURRENCY}{total_budget:,.0f}"
)

c2.metric(
    "Total Spent",
    f"{CURRENCY}{total_spent:,.0f}"
)

c3.metric(
    "Remaining",
    f"{CURRENCY}{remaining:,.0f}",
    delta_color="normal"
)

c4.metric(
    "Budget Usage",
    f"{usage:.1f}%"
)

if total_budget > 0:

    st.progress(min(usage / 100, 1.0))

    if usage >= 100:
        st.error(
            "⚠️ You have exceeded your total planned budget!"
        )

    elif usage >= 80:
        st.warning(
            "⚠️ You have used at least 80% of your budget."
        )

    else:
        st.success(
            "You're currently within your overall budget!"
        )

else:
    st.info("Set your first budget to start tracking spending.")

st.divider()


# ---------------- ADD / UPDATE BUDGET ----------------

st.subheader("➕ Create or Update Budget")

expense_categories = get_categories("Expense")

with st.expander("Set Monthly Budget", expanded=True):

    with st.form("budget_form"):

        b1, b2 = st.columns(2)

        with b1:

            category = st.selectbox(
                "Expense Category",
                expense_categories
            )

            budget_amount = st.number_input(
                "Monthly Spending Limit (₹)",
                min_value=1.0,
                value=5000.0,
                step=500.0
            )

        with b2:

            st.text_input(
                "Budget Month",
                value=datetime.strptime(
                    selected_month, "%Y-%m"
                ).strftime("%B %Y"),
                disabled=True
            )

            st.caption(
                "An existing budget for this category "
                "and month will be updated."
            )

        save_budget = st.form_submit_button(
            "Save Budget",
            type="primary",
            use_container_width=True
        )

        if save_budget:

            add_or_update_budget(
                category,
                budget_amount,
                selected_month
            )

            st.success(
                f"{category} budget saved successfully!"
            )

            st.rerun()


st.divider()


# ---------------- CATEGORY BUDGET TRACKING ----------------

st.subheader("📌 Category-wise Budget Tracking")

budgets = get_budgets(selected_month)
spending = get_monthly_spending(selected_month)

if budgets:

    for budget in budgets:

        category = budget["category"]

        limit = budget["monthly_limit"]

        spent = spending.get(category, 0)

        balance = limit - spent

        percentage = (
            spent / limit * 100
            if limit > 0 else 0
        )

        st.markdown(
            f"""
            <div class="budget-card">
                <div class="budget-title">
                    {category}
                </div>
                <div class="budget-amount">
                    {CURRENCY}{spent:,.2f}
                    <span style="font-size:13px;color:#94A3B8;">
                        / {CURRENCY}{limit:,.2f}
                    </span>
                </div>
                <div class="budget-caption">
                    {percentage:.1f}% of budget used
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.progress(min(percentage / 100, 1.0))

        col1, col2 = st.columns([3, 1])

        with col1:

            if percentage >= 100:

                st.error(
                    f"Over budget by {CURRENCY}{abs(balance):,.2f}"
                )

            elif percentage >= 80:

                st.warning(
                    f"Budget almost exhausted! "
                    f"{CURRENCY}{balance:,.2f} remaining."
                )

            else:

                st.success(
                    f"{CURRENCY}{balance:,.2f} remaining."
                )

        with col2:

            st.caption(f"Used: {percentage:.1f}%")

        st.write("")

else:

    st.info(
        "No budgets found for this month. "
        "Create your first budget above."
    )


st.divider()


# ---------------- BUDGET COMPARISON ----------------

st.subheader("📈 Budget vs Actual Spending")

if budgets:

    comparison = pd.DataFrame(budgets)

    comparison["Actual Spending"] = (
        comparison["category"].map(spending).fillna(0)
    )

    comparison = comparison.rename(columns={
        "category": "Category",
        "monthly_limit": "Planned Budget"
    })

    comparison = comparison[[
        "Category",
        "Planned Budget",
        "Actual Spending"
    ]]

    st.bar_chart(
        comparison.set_index("Category"),
        color=["#60A5FA", "#34D399"]
    )

    st.dataframe(
        comparison,
        use_container_width=True,
        hide_index=True
    )


st.divider()


# ---------------- DELETE BUDGET ----------------

st.subheader("🗑️ Manage Budgets")

budgets = get_budgets(selected_month)

if budgets:

    budget_lookup = {
        item["id"]: item for item in budgets
    }

    selected_budget_id = st.selectbox(
        "Select budget to remove",
        options=list(budget_lookup.keys()),
        format_func=lambda x: (
            f"{budget_lookup[x]['category']} - "
            f"{CURRENCY}{budget_lookup[x]['monthly_limit']:,.0f}"
        )
    )

    confirm = st.checkbox(
        "I confirm that I want to delete this budget."
    )

    if st.button(
        "Delete Budget",
        disabled=not confirm,
        type="primary"
    ):

        delete_budget(selected_budget_id)

        st.success("Budget deleted successfully!")

        st.rerun()

else:

    st.caption("No budgets available to delete.")


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "FinTrack AI | Intelligent Budget Management"
)
