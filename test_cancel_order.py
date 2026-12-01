import sqlite3
import tempfile
from pathlib import Path

from src.database import db


# Temporary database: real shop data will not change.
temp_file = tempfile.NamedTemporaryFile(
    suffix=".db",
    delete=False
)
temp_path = Path(temp_file.name)
temp_file.close()

original_connection = db.get_connection


def temporary_connection():
    return sqlite3.connect(temp_path)


try:
    db.get_connection = temporary_connection

    connection = sqlite3.connect(temp_path)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            customer_name TEXT,
            total_amount REAL,
            status TEXT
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

    cursor.execute("""
        CREATE TABLE inventory (
            product_name TEXT PRIMARY KEY,
            stock INTEGER,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Required for stock movement logging
    cursor.execute("""
        CREATE TABLE stock_movements (
            movement_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            movement_type TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            previous_stock INTEGER NOT NULL,
            new_stock INTEGER NOT NULL,
            reason TEXT,
            reference_id TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        INSERT INTO orders VALUES
        (1, 'Test Customer', 240, 'Approved')
    """)

    cursor.execute("""
        INSERT INTO order_items
        (order_id, product_name, quantity, price, subtotal)
        VALUES (1, 'Parle-G Biscuit', 2, 120, 240)
    """)

    cursor.execute("""
        INSERT INTO inventory (product_name, stock)
        VALUES ('Parle-G Biscuit', 61)
    """)

    connection.commit()
    connection.close()

    # First cancellation
    result = db.cancel_order(1)
    print("CANCELLATION RESULT:", result)

    connection = sqlite3.connect(temp_path)
    cursor = connection.cursor()

    cursor.execute(
        "SELECT stock FROM inventory WHERE product_name = ?",
        ("Parle-G Biscuit",)
    )
    stock = cursor.fetchone()[0]

    cursor.execute(
        "SELECT status FROM orders WHERE order_id = 1"
    )
    status = cursor.fetchone()[0]

    print("RESTORED STOCK:", stock)
    print("ORDER STATUS:", status)

    cursor.execute("""
        SELECT COUNT(*) FROM stock_movements
        WHERE reference_id = '1'
    """)
    movement_count = cursor.fetchone()[0]

    print("STOCK MOVEMENT RECORDS:", movement_count)

    connection.close()

    assert stock == 63, "Stock restoration failed"
    assert status == "Cancelled", "Order status update failed"
    assert movement_count == 1, "Stock movement was not recorded"

    # Second cancellation must be rejected
    try:
        db.cancel_order(1)
        raise AssertionError("Duplicate cancellation was allowed")
    except ValueError as error:
        print("DUPLICATE CANCELLATION BLOCKED:", error)

    connection = sqlite3.connect(temp_path)
    cursor = connection.cursor()

    cursor.execute(
        "SELECT stock FROM inventory WHERE product_name = ?",
        ("Parle-G Biscuit",)
    )
    final_stock = cursor.fetchone()[0]

    connection.close()

    assert final_stock == 63, "Stock was restored more than once"

    print("\nALL CANCELLATION TESTS PASSED!")

finally:
    db.get_connection = original_connection

    if temp_path.exists():
        temp_path.unlink()