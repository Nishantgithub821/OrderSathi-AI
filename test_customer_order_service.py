
import sqlite3
import tempfile
from pathlib import Path

from src.database import db, customer_db
from src.services import customer_order_service as service


temp_file = tempfile.NamedTemporaryFile(
    suffix=".db",
    delete=False
)
temp_path = Path(temp_file.name)
temp_file.close()

original_db_connection = db.get_connection
original_customer_connection = customer_db.get_connection
original_service_connection = service.get_connection


def temporary_connection():
    return sqlite3.connect(temp_path)


try:
    db.get_connection = temporary_connection
    customer_db.get_connection = temporary_connection
    service.get_connection = temporary_connection

    connection = temporary_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            customer_name TEXT,
            total_amount REAL,
            status TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE order_items (
            item_id INTEGER PRIMARY KEY,
            order_id INTEGER,
            product_name TEXT,
            quantity INTEGER,
            price REAL,
            subtotal REAL
        )
    """)

    connection.commit()
    connection.close()

    customer_db.initialize_customer_table()

    customer_id = customer_db.save_customer(
        "Rahul Sharma",
        "9876543210",
        "Chandigarh"
    )

    connection = temporary_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO orders
        (order_id, customer_name, total_amount, status)
        VALUES (1, 'Rahul Sharma', 500, 'Approved')
    """)

    cursor.execute("""
        INSERT INTO orders
        (order_id, customer_name, total_amount, status)
        VALUES (2, 'Rahul Sharma', 300, 'Cancelled')
    """)

    connection.commit()
    connection.close()

    service.initialize_customer_order_link()

    service.link_order_to_customer(1, customer_id)
    service.link_order_to_customer(2, customer_id)

    history = service.get_customer_order_history(customer_id)

    print("CUSTOMER ORDER HISTORY:")
    print(history)

    assert history["total_orders"] == 2
    assert history["total_spending"] == 500.0

    print("\nCUSTOMER ORDER LINK TEST PASSED!")

finally:
    db.get_connection = original_db_connection
    customer_db.get_connection = original_customer_connection
    service.get_connection = original_service_connection

    if temp_path.exists():
        temp_path.unlink()
