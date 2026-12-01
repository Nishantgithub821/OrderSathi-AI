
import sqlite3
from src.database.db import get_connection

ALLOWED_CATEGORIES = {
    "Rent", "Electricity", "Salary", "Transport",
    "Maintenance", "Packaging", "Other"
}


def initialize_expense_table():
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                expense_id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                amount REAL NOT NULL,
                description TEXT,
                expense_date DATE DEFAULT CURRENT_DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        connection.commit()
    finally:
        connection.close()


def add_expense(category, amount, description=""):
    category = str(category).strip()

    if category not in ALLOWED_CATEGORIES:
        raise ValueError("Invalid expense category")

    try:
        amount = float(amount)
    except (ValueError, TypeError):
        raise ValueError("Expense amount must be a valid number")

    if amount <= 0:
        raise ValueError("Expense amount must be greater than zero")

    initialize_expense_table()
    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("""
            INSERT INTO expenses (category, amount, description)
            VALUES (?, ?, ?)
        """, (category, amount, str(description).strip()))

        expense_id = cursor.lastrowid
        connection.commit()
        return expense_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_all_expenses():
    initialize_expense_table()
    connection = get_connection()
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT expense_id, category, amount, description,
                   expense_date, created_at
            FROM expenses
            ORDER BY expense_id DESC
        """)
        return [dict(row) for row in cursor.fetchall()]
    finally:
        connection.close()


def get_expense_summary():
    initialize_expense_table()
    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT category, SUM(amount), COUNT(*)
            FROM expenses
            GROUP BY category
            ORDER BY SUM(amount) DESC
        """)

        categories = [
            {
                "category": row[0],
                "total_amount": round(float(row[1]), 2),
                "expense_count": row[2]
            }
            for row in cursor.fetchall()
        ]

        cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM expenses")
        total = round(float(cursor.fetchone()[0]), 2)

        return {
            "total_expenses": total,
            "total_entries": sum(x["expense_count"] for x in categories),
            "categories": categories
        }

    finally:
        connection.close()
