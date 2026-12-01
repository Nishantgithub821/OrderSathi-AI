
import sqlite3
import tempfile
from pathlib import Path

from src.database import db, customer_db
from src.services import customer_order_service, credit_service


temp_file = tempfile.NamedTemporaryFile(
    suffix=".db",
    delete=False
)
temp_path = Path(temp_file.name)
temp_file.close()

original_functions = {
    "db": db.get_connection,
    "customer_db": customer_db.get_connection,
    "customer_order_service": customer_order_service.get_connection,
    "credit_service": credit_service.get_connection
}


def temporary_connection():
    return sqlite3.connect(temp_path)


try:
    db.get_connection = temporary_connection
    customer_db.get_connection = temporary_connection
    customer_order_service.get_connection = temporary_connection
    credit_service.get_connection = temporary_connection

    connection = temporary_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY,
            customer_name TEXT,
            phone TEXT,
            address TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            customer_name TEXT,
            total_amount REAL,
            status TEXT,
            customer_id INTEGER
        )
    """)

    cursor.execute("""
        INSERT INTO customers
        VALUES (1, 'Rahul Sharma', '9876543210', 'Chandigarh')
    """)

    cursor.execute("""
        INSERT INTO orders
        VALUES (1, 'Rahul Sharma', 1000, 'Approved', 1)
    """)

    cursor.execute("""
        INSERT INTO orders
        VALUES (2, 'Rahul Sharma', 500, 'Cancelled', 1)
    """)

    cursor.execute("""
        INSERT INTO orders
        VALUES (3, 'Rahul Sharma', 300, 'Rejected', 1)
    """)

    connection.commit()
    connection.close()

    credit_service.initialize_credit_table()

    balance = credit_service.get_customer_balance(1)
    print("INITIAL BALANCE:", balance)

    assert balance["total_orders"] == 1000
    assert balance["outstanding"] == 1000

    payment_id = credit_service.record_customer_payment(
        customer_id=1,
        amount=400,
        payment_method="UPI",
        notes="First payment"
    )

    print("PAYMENT ID:", payment_id)

    balance = credit_service.get_customer_balance(1)
    print("UPDATED BALANCE:", balance)

    assert balance["total_payments"] == 400
    assert balance["outstanding"] == 600

    history = credit_service.get_customer_payment_history(1)
    print("PAYMENT HISTORY:", history)

    assert len(history) == 1

    try:
        credit_service.record_customer_payment(1, 700)
        raise AssertionError("Overpayment was accepted")
    except ValueError as error:
        print("OVERPAYMENT BLOCKED:", error)

    print("\nALL CREDIT TESTS PASSED!")

finally:
    db.get_connection = original_functions["db"]
    customer_db.get_connection = original_functions["customer_db"]
    customer_order_service.get_connection = original_functions["customer_order_service"]
    credit_service.get_connection = original_functions["credit_service"]

    if temp_path.exists():
        temp_path.unlink()
