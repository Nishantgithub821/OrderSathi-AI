
from src.database.db import get_connection
from src.services.customer_order_service import initialize_customer_order_link


def initialize_credit_table():
    """Create customer payment ledger."""

    initialize_customer_order_link()
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS customer_payments (
                payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                payment_method TEXT DEFAULT 'Cash',
                notes TEXT,
                payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (customer_id)
                    REFERENCES customers(customer_id)
            )
        """)

        connection.commit()

    finally:
        connection.close()


def get_customer_balance(customer_id):
    """Calculate approved purchases, payments and outstanding balance."""

    initialize_credit_table()
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT COALESCE(SUM(total_amount), 0)
            FROM orders
            WHERE customer_id = ?
            AND status = 'Approved'
        """, (customer_id,))

        total_orders = float(cursor.fetchone()[0])

        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM customer_payments
            WHERE customer_id = ?
        """, (customer_id,))

        total_payments = float(cursor.fetchone()[0])

        return {
            "customer_id": customer_id,
            "total_orders": round(total_orders, 2),
            "total_payments": round(total_payments, 2),
            "outstanding": round(total_orders - total_payments, 2)
        }

    finally:
        connection.close()


def record_customer_payment(
    customer_id,
    amount,
    payment_method="Cash",
    notes=""
):
    """Record a customer payment without allowing overpayment."""

    try:
        amount = float(amount)
    except (ValueError, TypeError):
        raise ValueError("Payment amount must be a valid number")

    if amount <= 0:
        raise ValueError("Payment amount must be greater than zero")

    allowed_methods = {"Cash", "UPI", "Bank Transfer", "Cheque"}

    if payment_method not in allowed_methods:
        raise ValueError("Invalid payment method")

    initialize_credit_table()
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT customer_id
            FROM customers
            WHERE customer_id = ?
        """, (customer_id,))

        if cursor.fetchone() is None:
            raise ValueError("Customer not found")

        cursor.execute("""
            SELECT COALESCE(SUM(total_amount), 0)
            FROM orders
            WHERE customer_id = ?
            AND status = 'Approved'
        """, (customer_id,))

        total_orders = float(cursor.fetchone()[0])

        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM customer_payments
            WHERE customer_id = ?
        """, (customer_id,))

        total_payments = float(cursor.fetchone()[0])

        outstanding = total_orders - total_payments

        if amount > outstanding + 0.000001:
            raise ValueError(
                f"Payment exceeds outstanding balance: "
                f"₹{max(outstanding, 0):,.2f}"
            )

        cursor.execute("""
            INSERT INTO customer_payments
            (customer_id, amount, payment_method, notes)
            VALUES (?, ?, ?, ?)
        """, (
            customer_id,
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


def get_customer_payment_history(customer_id):
    """Return all payments received from a customer."""

    initialize_credit_table()
    connection = get_connection()
    connection.row_factory = __import__("sqlite3").Row

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                payment_id,
                amount,
                payment_method,
                notes,
                payment_date
            FROM customer_payments
            WHERE customer_id = ?
            ORDER BY payment_id DESC
        """, (customer_id,))

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()

