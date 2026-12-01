
import sqlite3
import tempfile
from pathlib import Path

from src.database import customer_db


# Temporary database: real shop database untouched.
temp_file = tempfile.NamedTemporaryFile(
    suffix=".db",
    delete=False
)
temp_path = Path(temp_file.name)
temp_file.close()

original_connection = customer_db.get_connection


def temporary_connection():
    return sqlite3.connect(temp_path)


try:
    customer_db.get_connection = temporary_connection

    # Create customer table
    customer_db.initialize_customer_table()

    # Save customers
    first_id = customer_db.save_customer(
        "Rahul Sharma",
        "9876543210",
        "Sector 22, Chandigarh"
    )

    second_id = customer_db.save_customer(
        "Amit Kumar",
        "9876501234",
        "Mohali"
    )

    print("SAVED CUSTOMER IDS:", first_id, second_id)

    # Get all customers
    customers = customer_db.get_customers()

    print("\nALL CUSTOMERS:")
    for customer in customers:
        print(customer)

    # Search customer
    results = customer_db.search_customer("Rahul")

    print("\nSEARCH RESULTS:")
    for customer in results:
        print(customer)

    assert len(customers) == 2
    assert len(results) == 1
    assert results[0]["customer_name"] == "Rahul Sharma"

    # Invalid customer name
    try:
        customer_db.save_customer("")
        raise AssertionError("Empty customer name was accepted")
    except ValueError:
        print("\nEMPTY CUSTOMER NAME BLOCKED")

    print("\nALL CUSTOMER TESTS PASSED!")

finally:
    customer_db.get_connection = original_connection

    if temp_path.exists():
        temp_path.unlink()
