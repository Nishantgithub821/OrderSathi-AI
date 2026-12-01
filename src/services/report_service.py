
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "ordersathi.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def get_business_summary():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                COUNT(*),
                COALESCE(SUM(total_amount), 0)
            FROM orders
        """)

        order_count, total_sales = cursor.fetchone()

        cursor.execute("""
            SELECT
                COUNT(*),
                COALESCE(SUM(total_amount), 0)
            FROM purchases
        """)

        purchase_count, total_purchases = cursor.fetchone()

        cursor.execute("""
            SELECT COUNT(*)
            FROM inventory
        """)

        total_products = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM inventory
            WHERE stock <= reorder_level
        """)

        low_stock_count = cursor.fetchone()[0]

        return {
            "total_orders": order_count,
            "total_sales": round(total_sales, 2),
            "total_purchases": round(total_purchases, 2),
            "total_purchase_records": purchase_count,
            "total_products": total_products,
            "low_stock_products": low_stock_count
        }

    finally:
        connection.close()


def get_recent_sales(limit=10):
    connection = get_connection()
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                order_id,
                customer_name,
                total_amount,
                status,
                created_at
            FROM orders
            ORDER BY order_id DESC
            LIMIT ?
        """, (limit,))

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


def get_recent_purchases(limit=10):
    connection = get_connection()
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                purchase_id,
                supplier_name,
                product_name,
                quantity,
                price_per_bag,
                total_amount,
                purchase_date
            FROM purchases
            ORDER BY purchase_id DESC
            LIMIT ?
        """, (limit,))

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()
