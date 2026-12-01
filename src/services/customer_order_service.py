
import sqlite3

from src.database.db import get_connection
from src.database.customer_db import initialize_customer_table


def initialize_customer_order_link():
    """Add customer_id to orders table if it does not exist."""

    initialize_customer_table()
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("PRAGMA table_info(orders)")
        columns = [row[1] for row in cursor.fetchall()]

        if "customer_id" not in columns:
            cursor.execute("""
                ALTER TABLE orders
                ADD COLUMN customer_id INTEGER
            """)

        connection.commit()

    finally:
        connection.close()


def link_order_to_customer(order_id, customer_id):
    """Link an existing order to a registered customer."""

    initialize_customer_order_link()
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT customer_id FROM customers WHERE customer_id = ?",
            (customer_id,)
        )

        if cursor.fetchone() is None:
            raise ValueError("Customer not found")

        cursor.execute(
            "SELECT order_id FROM orders WHERE order_id = ?",
            (order_id,)
        )

        if cursor.fetchone() is None:
            raise ValueError("Order not found")

        cursor.execute("""
            UPDATE orders
            SET customer_id = ?
            WHERE order_id = ?
        """, (customer_id, order_id))

        connection.commit()

        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_customer_order_history(customer_id):
    """Get all orders and total spending for one customer."""

    initialize_customer_order_link()
    connection = get_connection()
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                o.order_id,
                o.customer_name,
                o.total_amount,
                o.status,
                o.created_at
            FROM orders o
            WHERE o.customer_id = ?
            ORDER BY o.order_id DESC
        """, (customer_id,))

        orders = [dict(row) for row in cursor.fetchall()]

        total_spending = sum(
            float(order["total_amount"] or 0)
            for order in orders
            if order["status"] != "Cancelled"
        )

        return {
            "customer_id": customer_id,
            "total_orders": len(orders),
            "total_spending": round(total_spending, 2),
            "orders": orders
        }

    finally:
        connection.close()
