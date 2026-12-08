
import streamlit as st
import pandas as pd

from datetime import date

from database.db import initialize_database, get_transactions

from utils.ai_assistant import generate_financial_response

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="FinTrack AI Assistant",
    page_icon="🤖",
    layout="wide"
)

initialize_database()

st.title("🤖 FinTrack AI Assistant")

st.caption(
    "Your intelligent personal finance companion."
)

st.divider()

# ---------------- LOAD FINANCIAL DATA ----------------

records = get_transactions()

df = pd.DataFrame(records)

if not df.empty:

    df["amount"] = pd.to_numeric(
        df["amount"], errors="coerce"
    )

    df["transaction_date"] = pd.to_datetime(
        df["transaction_date"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["amount", "transaction_date"]
    )

else:

    df = pd.DataFrame(columns=[
        "title", "amount", "type",
        "category", "transaction_date"
    ])

# ---------------- GENERATE FINANCIAL CONTEXT ----------------

def create_financial_context(data):

    if data.empty:

        return """
No financial transactions have been recorded yet.

The user needs to add transactions before personalized
financial analysis can be performed.
"""

    income = data.loc[
        data["type"] == "Income", "amount"
    ].sum()

    expenses = data.loc[
        data["type"] == "Expense", "amount"
    ].sum()

    balance = income - expenses

    savings_rate = (
        balance / income * 100
        if income > 0 else 0
    )

    expense_data = data[
        data["type"] == "Expense"
    ]

    category_spending = (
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

    top_categories = (
        category_spending.head(5).to_dict()
    )

    return f"""
FINANCIAL SUMMARY

Total Recorded Income: ₹{income:,.2f}

Total Recorded Expenses: ₹{expenses:,.2f}

Net Balance: ₹{balance:,.2f}

Savings Rate: {savings_rate:.2f}%

Total Transactions: {len(data)}

TOP EXPENSE CATEGORIES:
{top_categories}

MONTHLY FINANCIAL HISTORY:
{monthly_summary.to_string()}

DATA PERIOD:
{data["transaction_date"].min().date()}
to
{data["transaction_date"].max().date()}

All figures are based on recorded transactions.
The net balance is calculated as recorded income
minus recorded expenses.
"""

financial_context = create_financial_context(df)

# ---------------- FINANCIAL SNAPSHOT ----------------

st.subheader("📊 Your Financial Snapshot")

if not df.empty:

    income = df.loc[
        df["type"] == "Income", "amount"
    ].sum()

    expenses = df.loc[
        df["type"] == "Expense", "amount"
    ].sum()

    balance = income - expenses

    savings_rate = (
        balance / income * 100
        if income > 0 else 0
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Income", f"₹{income:,.0f}")

    c2.metric("Expenses", f"₹{expenses:,.0f}")

    c3.metric("Net Balance", f"₹{balance:,.0f}")

    c4.metric("Savings Rate", f"{savings_rate:.1f}%")

else:

    st.info(
        "Add transactions to unlock personalized "
        "financial intelligence."
    )

st.divider()

# ---------------- CHAT INTERFACE ----------------

st.subheader("💬 Ask FinTrack AI")

if "ai_chat_history" not in st.session_state:

    st.session_state.ai_chat_history = []

# ---------------- QUICK QUESTIONS ----------------

st.markdown("**Try asking:**")

q1, q2 = st.columns(2)
q3, q4 = st.columns(2)

quick_question = None

with q1:

    if st.button(
        "💸 Analyze my spending",
        use_container_width=True
    ):

        quick_question = (
            "Analyze my overall spending patterns "
            "and identify my biggest expenses."
        )

with q2:

    if st.button(
        "💰 How can I save more?",
        use_container_width=True
    ):

        quick_question = (
            "Analyze my financial data and suggest "
            "practical ways to increase my savings."
        )

with q3:

    if st.button(
        "📊 Monthly performance",
        use_container_width=True
    ):

        quick_question = (
            "Give me a summary of my monthly income "
            "and expenses."
        )

with q4:

    if st.button(
        "🔍 Find spending problems",
        use_container_width=True
    ):

        quick_question = (
            "Identify my highest spending categories "
            "and potential areas to reduce expenses."
        )

# ---------------- DISPLAY CHAT HISTORY ----------------

for message in st.session_state.ai_chat_history:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

# ---------------- CHAT INPUT ----------------

user_question = st.chat_input(
    "Ask anything about your finances..."
)

if quick_question:

    user_question = quick_question

# ---------------- GENERATE AI RESPONSE ----------------

if user_question:

    st.session_state.ai_chat_history.append({
        "role": "user",
        "content": user_question
    })

    with st.chat_message("user"):

        st.markdown(user_question)

    with st.chat_message("assistant"):

        with st.spinner(
            "FinTrack AI is analyzing your finances..."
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
                    "Unable to generate an AI response. "
                    "Please check your API key and connection."
                )

                st.caption(str(error))

                st.session_state.ai_chat_history.pop()

# ---------------- CHAT CONTROLS ----------------

st.divider()

col1, col2 = st.columns([3, 1])

with col2:

    if st.button(
        "🗑️ Clear Chat",
        use_container_width=True
    ):

        st.session_state.ai_chat_history = []

        st.rerun()

# ---------------- MONTHLY AI REPORT ----------------

st.divider()

st.subheader("📄 AI Financial Report")

st.write(
    "Generate an AI-written report based on your "
    "recorded financial history."
)

if st.button(
    "✨ Generate Financial Report",
    type="primary"
):

    with st.spinner("Preparing your financial report..."):

        try:

            report = generate_financial_response(
                question=(
                    "Create a detailed financial report "
                    "covering income, expenses, savings, "
                    "monthly trends, spending categories "
                    "and practical recommendations. "
                    "Use headings and bullet points."
                ),
                financial_context=financial_context
            )

            st.markdown(report)

        except Exception as error:

            st.error("Unable to generate the report.")

            st.caption(str(error))

# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "FinTrack AI | AI-powered personal finance intelligence"
)

st.caption(
    "AI-generated suggestions are informational and "
    "should not replace professional financial advice."
)