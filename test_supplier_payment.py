
import sqlite3
import tempfile
from pathlib import Path

from src.database import db
from src.services import supplier_payment_service as service


temp_file = tempfile.NamedTemporaryFile(
    suffix=".db",
    delete=False
)
temp_path = Path(temp_file.name)
temp_file.close()

original_connection = db.get_connection
original_service_connection = service.get_connection


def temporary_connection():
    return sqlite3.connect(temp_path)


try:
    db.get_connection = temporary_connection
    service.get_connection = temporary_connection

    connection = temporary_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE purchases (
            purchase_id INTEGER PRIMARY KEY,
            supplier_name TEXT,
            product_name TEXT,
            quantity INTEGER,
            price_per_bag REAL,
            total_amount REAL,
            purchase_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        INSERT INTO purchases
        (supplier_name, product_name, quantity, price_per_bag, total_amount)
        VALUES ('Agro Suppliers', 'Khal', 5, 920, 4600)
    """)

    connection.commit()
    connection.close()

    service.initialize_supplier_payment_table()

    # Initial balance
    balance = service.get_supplier_balance("Agro Suppliers")
    print("INITIAL BALANCE:", balance)

    assert balance["total_purchases"] == 4600
    assert balance["outstanding"] == 4600

    # Record partial payment
    payment_id = service.record_supplier_payment(
        supplier_name="Agro Suppliers",
        amount=1600,
        payment_method="UPI",
        notes="First supplier payment"
    )

    print("PAYMENT ID:", payment_id)

    # Updated balance
    balance = service.get_supplier_balance("Agro Suppliers")
    print("UPDATED BALANCE:", balance)

    assert balance["total_payments"] == 1600
    assert balance["outstanding"] == 3000

    # Payment history
    history = service.get_supplier_payment_history("Agro Suppliers")
    print("PAYMENT HISTORY:", history)

    assert len(history) == 1

    # Overpayment should be blocked
    try:
        service.record_supplier_payment(
            "Agro Suppliers",
            3500
        )
        raise AssertionError("Overpayment was accepted")

    except ValueError as error:
        print("OVERPAYMENT BLOCKED:", error)

    print("\nALL SUPPLIER PAYMENT TESTS PASSED!")

finally:
    db.get_connection = original_connection
    service.get_connection = original_service_connection

    if temp_path.exists():
        temp_path.unlink()
