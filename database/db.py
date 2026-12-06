
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "fintrack.db"


# ---------------- DATABASE CONNECTION ----------------

def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


# ---------------- INITIALIZE DATABASE ----------------

def initialize_database():
    conn = get_connection()

    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0),
                type TEXT NOT NULL CHECK(type IN ('Income', 'Expense')),
                category TEXT NOT NULL,
                transaction_date TEXT NOT NULL,
                notes TEXT DEFAULT '',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS budgets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                monthly_limit REAL NOT NULL CHECK(monthly_limit > 0),
                month TEXT NOT NULL,
                UNIQUE(category, month)
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                type TEXT NOT NULL
            )
        """)

        default_categories = [
            ("Food", "Expense"),
            ("Transport", "Expense"),
            ("Shopping", "Expense"),
            ("Entertainment", "Expense"),
            ("Bills", "Expense"),
            ("Health", "Expense"),
            ("Education", "Expense"),
            ("Other", "Expense"),
            ("Salary", "Income"),
            ("Freelance", "Income"),
            ("Business", "Income"),
            ("Investment", "Income")
        ]

        conn.executemany("""
            INSERT OR IGNORE INTO categories (name, type)
            VALUES (?, ?)
        """, default_categories)

        conn.commit()

    finally:
        conn.close()


# ---------------- CREATE TRANSACTION ----------------

def add_transaction(title, amount, transaction_type,
                    category, transaction_date, notes=""):

    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO transactions
            (title, amount, type, category, transaction_date, notes)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            title,
            amount,
            transaction_type,
            category,
            transaction_date,
            notes
        ))

        conn.commit()

    finally:
        conn.close()


# ---------------- READ TRANSACTIONS ----------------

def get_transactions():
    conn = get_connection()

    try:
        rows = conn.execute("""
            SELECT
                id,
                title,
                amount,
                type,
                category,
                transaction_date,
                notes
            FROM transactions
            ORDER BY transaction_date DESC, id DESC
        """).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()


# ---------------- UPDATE TRANSACTION ----------------

def update_transaction(transaction_id, title, amount,
                       transaction_type, category,
                       transaction_date, notes=""):

    conn = get_connection()

    try:
        conn.execute("""
            UPDATE transactions
            SET title = ?,
                amount = ?,
                type = ?,
                category = ?,
                transaction_date = ?,
                notes = ?
            WHERE id = ?
        """, (
            title,
            amount,
            transaction_type,
            category,
            transaction_date,
            notes,
            transaction_id
        ))

        conn.commit()

    finally:
        conn.close()


# ---------------- DELETE TRANSACTION ----------------

def delete_transaction(transaction_id):
    conn = get_connection()

    try:
        conn.execute("""
            DELETE FROM transactions
            WHERE id = ?
        """, (transaction_id,))

        conn.commit()

    finally:
        conn.close()


# ---------------- GET CATEGORIES ----------------

def get_categories(category_type=None):
    conn = get_connection()

    try:
        if category_type:
            rows = conn.execute("""
                SELECT name FROM categories
                WHERE type = ?
                ORDER BY name
            """, (category_type,)).fetchall()
        else:
            rows = conn.execute("""
                SELECT name FROM categories
                ORDER BY name
            """).fetchall()

        return [row["name"] for row in rows]

    finally:
        conn.close()


# ---------------- INITIALIZE ON DIRECT EXECUTION ----------------

if __name__ == "__main__":
    initialize_database()
    print("FinTrack AI database initialized successfully!")

# ---------------- BUDGET MANAGEMENT ----------------

def add_or_update_budget(category, monthly_limit, month):
    """
    Add a new monthly budget or update an existing
    budget for the same category and month.
    """

    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO budgets (category, monthly_limit, month)
            VALUES (?, ?, ?)
            ON CONFLICT(category, month)
            DO UPDATE SET monthly_limit = excluded.monthly_limit
        """, (category, monthly_limit, month))

        conn.commit()

    finally:
        conn.close()


# ---------------- GET MONTHLY BUDGETS ----------------

def get_budgets(month):
    conn = get_connection()

    try:
        rows = conn.execute("""
            SELECT id, category, monthly_limit, month
            FROM budgets
            WHERE month = ?
            ORDER BY category
        """, (month,)).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()


# ---------------- DELETE BUDGET ----------------

def delete_budget(budget_id):
    conn = get_connection()

    try:
        conn.execute("""
            DELETE FROM budgets
            WHERE id = ?
        """, (budget_id,))

        conn.commit()

    finally:
        conn.close()
