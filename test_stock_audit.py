
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "ordersathi.db"

connection = sqlite3.connect(
    f"file:{DB_PATH.as_posix()}?mode=ro",
    uri=True
)
connection.row_factory = sqlite3.Row

try:
    cursor = connection.cursor()

    print("\n========== PURCHASE TOTALS ==========")
    cursor.execute("""
        SELECT product_name, SUM(quantity) AS purchased
        FROM purchases
        GROUP BY product_name
    """)

    for row in cursor.fetchall():
        print(dict(row))

    print("\n========== SALES TOTALS ==========")
    cursor.execute("""
        SELECT product_name, SUM(quantity) AS sold
        FROM order_items
        GROUP BY product_name
    """)

    for row in cursor.fetchall():
        print(dict(row))

    print("\n========== CURRENT INVENTORY ==========")
    cursor.execute("""
        SELECT product_name, stock
        FROM inventory
        ORDER BY product_name
    """)

    for row in cursor.fetchall():
        print(dict(row))

    print("\n========== RECENT ORDERS ==========")
    cursor.execute("""
        SELECT order_id, customer_name, total_amount, created_at
        FROM orders
        ORDER BY order_id DESC
        LIMIT 10
    """)

    for row in cursor.fetchall():
        print(dict(row))

finally:
    connection.close()
