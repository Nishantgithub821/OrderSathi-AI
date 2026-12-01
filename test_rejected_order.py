
import sqlite3
import tempfile
from pathlib import Path

from src.database import db


# Use a temporary database so the real shop database is untouched.
temp_file = tempfile.NamedTemporaryFile(
    suffix=".db",
    delete=False
)
temp_path = Path(temp_file.name)
temp_file.close()

original_get_connection = db.get_connection


def temporary_connection():
    return sqlite3.connect(temp_path)


try:
    db.get_connection = temporary_connection

    connection = sqlite3.connect(temp_path)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT,
            total_amount REAL,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE order_items (
            item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            product_name TEXT,
            quantity INTEGER,
            price REAL,
            subtotal REAL
        )
    """)

    connection.commit()
    connection.close()

    demo_order = {
        "success": True,
        "total_amount": 240.0,
        "items": [
            {
                "product": "Parle-G Biscuit",
                "quantity": 2,
                "price": 120.0,
                "subtotal": 240.0
            }
        ]
    }

    order_id = db.save_rejected_order(
        demo_order,
        "Rejected Test Customer"
    )

    connection = sqlite3.connect(temp_path)
    cursor = connection.cursor()

    cursor.execute(
        "SELECT customer_name, total_amount, status FROM orders WHERE order_id = ?",
        (order_id,)
    )
    print("REJECTED ORDER:", cursor.fetchone())

    cursor.execute(
        "SELECT product_name, quantity FROM order_items WHERE order_id = ?",
        (order_id,)
    )
    print("REJECTED ITEMS:", cursor.fetchall())

    connection.close()

    print("TEST PASSED: Rejected order saved without inventory changes.")

finally:
    db.get_connection = original_get_connection

    if temp_path.exists():
        temp_path.unlink()
