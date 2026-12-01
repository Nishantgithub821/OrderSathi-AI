
import sqlite3

from src.database.db import get_connection


ALLOWED_METHODS = {
    "Cash",
    "UPI",
    "Bank Transfer",
    "Cheque"
}


def initialize_supplier_payment_table():
    """Create supplier payment ledger."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS supplier_payments (
                payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                supplier_name TEXT NOT NULL,
                amount REAL NOT NULL,
                payment_method TEXT NOT NULL DEFAULT 'Cash',
                notes TEXT,
                payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()

    finally:
        connection.close()


def get_supplier_balance(supplier_name):
    """Calculate supplier purchases, payments and outstanding."""

    supplier_name = str(supplier_name).strip()

    if not supplier_name:
        raise ValueError("Supplier name is required")

    initialize_supplier_payment_table()

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT COALESCE(SUM(total_amount), 0)
            FROM purchases
            WHERE LOWER(TRIM(supplier_name)) = LOWER(TRIM(?))
        """, (supplier_name,))

        total_purchases = float(cursor.fetchone()[0])

        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM supplier_payments
            WHERE LOWER(TRIM(supplier_name)) = LOWER(TRIM(?))
        """, (supplier_name,))

        total_payments = float(cursor.fetchone()[0])

        outstanding = total_purchases - total_payments

        return {
            "supplier_name": supplier_name,
            "total_purchases": round(total_purchases, 2),
            "total_payments": round(total_payments, 2),
            "outstanding": round(outstanding, 2)
        }

    finally:
        connection.close()


def record_supplier_payment(
    supplier_name,
    amount,
    payment_method="Cash",
    notes=""
):
    """Record a payment made to a supplier."""

    supplier_name = str(supplier_name).strip()

    if not supplier_name:
        raise ValueError("Supplier name is required")

    try:
        amount = float(amount)
    except (ValueError, TypeError):
        raise ValueError("Payment amount must be a valid number")

    if amount <= 0:
        raise ValueError("Payment amount must be greater than zero")

    if payment_method not in ALLOWED_METHODS:
        raise ValueError("Invalid payment method")

    initialize_supplier_payment_table()

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT COALESCE(SUM(total_amount), 0)
            FROM purchases
            WHERE LOWER(TRIM(supplier_name)) = LOWER(TRIM(?))
        """, (supplier_name,))

        total_purchases = float(cursor.fetchone()[0])

        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM supplier_payments
            WHERE LOWER(TRIM(supplier_name)) = LOWER(TRIM(?))
        """, (supplier_name,))

        total_payments = float(cursor.fetchone()[0])

        outstanding = total_purchases - total_payments

        if outstanding <= 0:
            raise ValueError("No outstanding balance for this supplier")

        if amount > outstanding + 0.000001:
            raise ValueError(
                f"Payment exceeds outstanding balance: "
                f"₹{outstanding:,.2f}"
            )

        cursor.execute("""
            INSERT INTO supplier_payments
            (supplier_name, amount, payment_method, notes)
            VALUES (?, ?, ?, ?)
        """, (
            supplier_name,
            amount,
            payment_method,
            str(notes).strip()
        ))

        payment_id = cursor.lastrowid
        connection.commit()

        return payment_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_supplier_payment_history(supplier_name):
    """Get payment history for one supplier."""

    supplier_name = str(supplier_name).strip()

    if not supplier_name:
        raise ValueError("Supplier name is required")

    initialize_supplier_payment_table()

    connection = get_connection()
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                payment_id,
                supplier_name,
                amount,
                payment_method,
                notes,
                payment_date
            FROM supplier_payments
            WHERE LOWER(TRIM(supplier_name)) = LOWER(TRIM(?))
            ORDER BY payment_id DESC
        """, (supplier_name,))

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()
