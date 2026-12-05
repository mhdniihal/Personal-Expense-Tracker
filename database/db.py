
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "fintrack.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database():
    with get_connection() as conn:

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


if __name__ == "__main__":
    initialize_database()
    print("FinTrack database initialized successfully!")
