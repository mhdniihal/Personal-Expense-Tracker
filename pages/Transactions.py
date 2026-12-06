
import streamlit as st
import pandas as pd

from datetime import date
from database.db import (
    initialize_database,
    add_transaction,
    get_transactions,
    update_transaction,
    delete_transaction,
    get_categories
)

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Transactions | FinTrack AI",
    page_icon="💳",
    layout="wide"
)

initialize_database()

CURRENCY = "₹"

st.title("💳 Transaction Management")
st.caption("Manage, monitor and organize all your financial transactions.")

st.divider()

# ---------------- LOAD DATABASE ----------------

def load_data():
    records = get_transactions()

    if records:
        return pd.DataFrame(records)

    return pd.DataFrame(columns=[
        "id", "title", "amount", "type",
        "category", "transaction_date", "notes"
    ])


df = load_data()


# ---------------- SUMMARY CARDS ----------------

income = df.loc[df["type"] == "Income", "amount"].sum()
expenses = df.loc[df["type"] == "Expense", "amount"].sum()

c1, c2, c3 = st.columns(3)

c1.metric("Total Transactions", len(df))
c2.metric("Total Income", f"{CURRENCY}{income:,.2f}")
c3.metric("Total Expenses", f"{CURRENCY}{expenses:,.2f}")

st.divider()


# ---------------- ADD TRANSACTION ----------------

st.subheader("➕ Add New Transaction")

with st.expander("Open transaction form", expanded=True):

    with st.form("add_transaction_form", clear_on_submit=True):

        col1, col2 = st.columns(2)

        with col1:
            title = st.text_input(
                "Transaction Name",
                placeholder="Example: Monthly Salary"
            )

            amount = st.number_input(
                "Amount (₹)",
                min_value=0.01,
                value=100.0,
                step=100.0
            )

            transaction_type = st.selectbox(
                "Transaction Type",
                ["Expense", "Income"]
            )

        with col2:
            categories = get_categories()

            category = st.selectbox(
                "Category",
                categories
            )

            transaction_date = st.date_input(
                "Transaction Date",
                value=date.today()
            )

            notes = st.text_input(
                "Notes",
                placeholder="Optional description"
            )

        submitted = st.form_submit_button(
            "Save Transaction",
            type="primary",
            use_container_width=True
        )

        if submitted:

            if not title.strip():
                st.error("Please enter a transaction name.")

            else:
                add_transaction(
                    title.strip(),
                    amount,
                    transaction_type,
                    category,
                    transaction_date.isoformat(),
                    notes.strip()
                )

                st.success("Transaction saved successfully!")
                st.rerun()


st.divider()


# ---------------- SEARCH AND FILTER ----------------

st.subheader("📋 Transaction History")

df = load_data()

if not df.empty:

    f1, f2, f3 = st.columns(3)

    with f1:
        search = st.text_input(
            "🔍 Search",
            placeholder="Search transaction..."
        )

    with f2:
        type_filter = st.selectbox(
            "Transaction Type",
            ["All", "Income", "Expense"]
        )

    with f3:
        category_options = ["All"] + get_categories()

        category_filter = st.selectbox(
            "Category",
            category_options
        )

    filtered = df.copy()

    if search:
        filtered = filtered[
            filtered["title"].str.contains(
                search, case=False, na=False
            )
        ]

    if type_filter != "All":
        filtered = filtered[
            filtered["type"] == type_filter
        ]

    if category_filter != "All":
        filtered = filtered[
            filtered["category"] == category_filter
        ]

    display_df = filtered.copy()

    display_df["amount"] = display_df.apply(
        lambda row: (
            f"+ {CURRENCY}{row['amount']:,.2f}"
            if row["type"] == "Income"
            else f"- {CURRENCY}{row['amount']:,.2f}"
        ),
        axis=1
    )

    display_df = display_df.rename(columns={
        "id": "ID",
        "title": "Transaction",
        "amount": "Amount",
        "type": "Type",
        "category": "Category",
        "transaction_date": "Date",
        "notes": "Notes"
    })

    st.caption(f"Showing {len(filtered)} transaction(s)")

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    # ---------------- CSV EXPORT ----------------

    csv_data = filtered.to_csv(index=False).encode("utf-8")

    st.download_button(
        "⬇️ Export Transactions to CSV",
        data=csv_data,
        file_name="fintrack_transactions.csv",
        mime="text/csv"
    )

else:
    st.info("No transactions yet. Add your first transaction above.")


st.divider()


# ---------------- EDIT TRANSACTION ----------------

st.subheader("✏️ Edit Transaction")

df = load_data()

if not df.empty:

    records = {
        int(row["id"]): row
        for _, row in df.iterrows()
    }

    selected_id = st.selectbox(
        "Select transaction to edit",
        options=list(records.keys()),
        format_func=lambda x: (
            f"#{x} | {records[x]['title']} | "
            f"{CURRENCY}{records[x]['amount']:,.2f}"
        )
    )

    selected = records[selected_id]

    with st.form("edit_transaction_form"):

        e1, e2 = st.columns(2)

        with e1:
            edit_title = st.text_input(
                "Transaction Name",
                value=str(selected["title"])
            )

            edit_amount = st.number_input(
                "Amount (₹)",
                min_value=0.01,
                value=float(selected["amount"]),
                step=100.0
            )

            edit_type = st.selectbox(
                "Type",
                ["Expense", "Income"],
                index=(
                    0 if selected["type"] == "Expense" else 1
                )
            )

        with e2:
            categories = get_categories()

            current_category = str(selected["category"])

            edit_category = st.selectbox(
                "Category",
                categories,
                index=(
                    categories.index(current_category)
                    if current_category in categories else 0
                )
            )

            edit_date = st.date_input(
                "Date",
                value=date.fromisoformat(
                    str(selected["transaction_date"])
                )
            )

            edit_notes = st.text_input(
                "Notes",
                value=str(selected["notes"] or "")
            )

        update_button = st.form_submit_button(
            "Update Transaction",
            type="primary",
            use_container_width=True
        )

        if update_button:

            if not edit_title.strip():
                st.error("Transaction name cannot be empty.")

            else:
                update_transaction(
                    selected_id,
                    edit_title.strip(),
                    edit_amount,
                    edit_type,
                    edit_category,
                    edit_date.isoformat(),
                    edit_notes.strip()
                )

                st.success("Transaction updated successfully!")
                st.rerun()

else:
    st.caption("Add a transaction before trying to edit one.")


st.divider()


# ---------------- DELETE TRANSACTION ----------------

st.subheader("🗑️ Delete Transaction")

df = load_data()

if not df.empty:

    delete_records = {
        int(row["id"]): row
        for _, row in df.iterrows()
    }

    delete_id = st.selectbox(
        "Select transaction to delete",
        options=list(delete_records.keys()),
        format_func=lambda x: (
            f"#{x} | {delete_records[x]['title']} | "
            f"{CURRENCY}{delete_records[x]['amount']:,.2f}"
        ),
        key="delete_transaction_select"
    )

    confirm_delete = st.checkbox(
        "I confirm that I want to permanently delete this transaction."
    )

    if st.button(
        "Delete Transaction",
        type="primary",
        disabled=not confirm_delete
    ):

        delete_transaction(delete_id)

        st.success("Transaction deleted successfully!")
        st.rerun()

else:
    st.caption("There are no transactions to delete.")
