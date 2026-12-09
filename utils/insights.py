
import streamlit as st
import pandas as pd

from database.db import initialize_database, get_transactions
from utils.ai_assistant import generate_financial_response


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="FinTrack AI Assistant",
    page_icon="🤖",
    layout="wide"
)

initialize_database()

st.title("🤖 FinTrack AI Assistant")

st.markdown(
    "Your intelligent personal finance companion. "
    "Understand your money with AI-powered insights."
)

st.divider()


# ==========================================
# LOAD TRANSACTION DATA
# ==========================================

records = get_transactions()

if records:
    df = pd.DataFrame(records)
else:
    df = pd.DataFrame()

if not df.empty:

    df["amount"] = pd.to_numeric(
        df["amount"],
        errors="coerce"
    )

    df["transaction_date"] = pd.to_datetime(
        df["transaction_date"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["amount", "transaction_date"]
    )

else:

    df = pd.DataFrame(
        columns=[
            "amount",
            "type",
            "category",
            "transaction_date"
        ]
    )


# ==========================================
# FINANCIAL DATA ANALYSIS
# ==========================================

def create_financial_context(data):

    if data.empty:

        return """
        No financial transactions are available.

        Ask the user to add transactions before
        providing personalized financial analysis.
        """

    income = data.loc[
        data["type"] == "Income",
        "amount"
    ].sum()

    expenses = data.loc[
        data["type"] == "Expense",
        "amount"
    ].sum()

    balance = income - expenses

    savings_rate = (
        (balance / income) * 100
        if income > 0 else 0
    )

    expense_data = data[
        data["type"] == "Expense"
    ]

    category_summary = (
        expense_data.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
    )

    monthly_data = data.copy()

    monthly_data["month"] = (
        monthly_data["transaction_date"]
        .dt.strftime("%Y-%m")
    )

    monthly_summary = (
        monthly_data.groupby(
            ["month", "type"]
        )["amount"]
        .sum()
        .unstack(fill_value=0)
    )

    for column in ["Income", "Expense"]:
        if column not in monthly_summary.columns:
            monthly_summary[column] = 0

    monthly_summary["Net Savings"] = (
        monthly_summary["Income"]
        - monthly_summary["Expense"]
    )

    return f"""
FINANCIAL SUMMARY

Total Income: ₹{income:,.2f}

Total Expenses: ₹{expenses:,.2f}

Net Balance: ₹{balance:,.2f}

Savings Rate: {savings_rate:.2f}%

Total Transactions: {len(data)}

CATEGORY-WISE EXPENSES:

{category_summary.to_string()}

MONTHLY FINANCIAL HISTORY:

{monthly_summary.to_string()}

DATA PERIOD:

From: {data["transaction_date"].min().date()}

To: {data["transaction_date"].max().date()}

All figures are calculated from recorded transactions.
Net balance means recorded income minus recorded expenses.
"""

financial_context = create_financial_context(df)


# ==========================================
# FINANCIAL SNAPSHOT
# ==========================================

st.subheader("📊 Your Financial Snapshot")

if not df.empty:

    total_income = df.loc[
        df["type"] == "Income",
        "amount"
    ].sum()

    total_expenses = df.loc[
        df["type"] == "Expense",
        "amount"
    ].sum()

    net_balance = total_income - total_expenses

    savings_rate = (
        net_balance / total_income * 100
        if total_income > 0 else 0
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "💰 Total Income",
        f"₹{total_income:,.2f}"
    )

    c2.metric(
        "💸 Total Expenses",
        f"₹{total_expenses:,.2f}"
    )

    c3.metric(
        "💎 Net Balance",
        f"₹{net_balance:,.2f}"
    )

    c4.metric(
        "📈 Savings Rate",
        f"{savings_rate:.1f}%"
    )

else:

    st.info(
        "No transactions found. Add some income "
        "and expenses to unlock financial insights."
    )


st.divider()


# ==========================================
# CHATBOT SESSION
# ==========================================

if "ai_chat_history" not in st.session_state:

    st.session_state.ai_chat_history = []


# ==========================================
# QUICK QUESTIONS
# ==========================================

st.subheader("💬 Ask FinTrack AI")

st.caption(
    "Ask questions about your financial records "
    "and receive intelligent insights."
)

st.markdown("**Quick questions:**")

col1, col2 = st.columns(2)

col3, col4 = st.columns(2)

quick_question = None

with col1:

    if st.button(
        "💸 Analyze my spending",
        width="stretch"
    ):

        quick_question = (
            "Analyze my overall spending patterns "
            "and identify my biggest expenses."
        )

with col2:

    if st.button(
        "💰 How can I save more?",
        width="stretch"
    ):

        quick_question = (
            "Analyze my financial data and suggest "
            "practical ways to increase my savings."
        )

with col3:

    if st.button(
        "📊 Monthly performance",
        width="stretch"
    ):

        quick_question = (
            "Give me a detailed summary of my "
            "monthly income and expenses."
        )

with col4:

    if st.button(
        "🔍 Find spending problems",
        width="stretch"
    ):

        quick_question = (
            "Identify my highest spending categories "
            "and suggest areas where I can reduce expenses."
        )


# ==========================================
# DISPLAY CHAT HISTORY
# ==========================================

for message in st.session_state.ai_chat_history:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# ==========================================
# CHAT INPUT
# ==========================================

user_question = st.chat_input(
    "Ask anything about your finances..."
)

if quick_question:

    user_question = quick_question


# ==========================================
# AI RESPONSE GENERATION
# ==========================================

if user_question:

    st.session_state.ai_chat_history.append({
        "role": "user",
        "content": user_question
    })

    with st.chat_message("user"):

        st.markdown(user_question)

    with st.chat_message("assistant"):

        with st.spinner(
            "🤖 FinTrack AI is analyzing your finances..."
        ):

            try:

                answer = generate_financial_response(
                    question=user_question,
                    financial_context=financial_context,
                    chat_history=st.session_state.ai_chat_history[:-1]
                )

                st.markdown(answer)

                st.session_state.ai_chat_history.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as error:

                st.error(
                    "Unable to generate an AI response."
                )

                st.exception(error)

                st.session_state.ai_chat_history.pop()


# ==========================================
# CHAT CONTROLS
# ==========================================

st.divider()

control1, control2 = st.columns([3, 1])

with control1:

    st.caption(
        "FinTrack AI uses your recorded transaction "
        "data to provide financial insights."
    )

with control2:

    if st.button(
        "🗑️ Clear Chat",
        width="stretch"
    ):

        st.session_state.ai_chat_history = []

        st.rerun()


# ==========================================
# AI FINANCIAL REPORT
# ==========================================

st.divider()

st.subheader("📄 AI Financial Report")

st.write(
    "Generate a detailed financial report "
    "using your recorded financial history."
)

if st.button(
    "✨ Generate Financial Report",
    type="primary",
    width="stretch"
):

    with st.spinner(
        "Generating your financial report..."
    ):

        try:

            report = generate_financial_response(
                question=(
                    "Generate a detailed financial report "
                    "with the following sections: "
                    "1. Overall financial performance. "
                    "2. Income analysis. "
                    "3. Expense analysis. "
                    "4. Highest spending categories. "
                    "5. Monthly savings analysis. "
                    "6. Practical recommendations. "
                    "Use clear headings and bullet points. "
                    "Only use the supplied financial data."
                ),
                financial_context=financial_context,
                chat_history=None
            )

            st.success(
                "Financial report generated successfully!"
            )

            st.markdown(report)

            st.download_button(
                label="⬇️ Download Financial Report",
                data=report,
                file_name="FinTrack_AI_Report.txt",
                mime="text/plain"
            )

        except Exception as error:

            st.error(
                "Unable to generate your financial report."
            )

            st.exception(error)


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "🤖 FinTrack AI | Intelligent Personal Finance Assistant"
)

st.caption(
    "AI-generated insights are informational and "
    "do not replace professional financial advice."
)
