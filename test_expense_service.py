import sqlite3
import tempfile
from pathlib import Path

from src.database import db
from src.services import expense_service as service


temp_file = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
temp_path = Path(temp_file.name)
temp_file.close()

original_db_connection = db.get_connection
original_service_connection = service.get_connection


def temporary_connection():
    return sqlite3.connect(temp_path)


try:
    db.get_connection = temporary_connection
    service.get_connection = temporary_connection

    service.initialize_expense_table()

    # Add expenses
    rent_id = service.add_expense("Rent", 5000, "Shop monthly rent")
    electricity_id = service.add_expense(
        "Electricity", 1200, "Electricity bill"
    )
    salary_id = service.add_expense(
        "Salary", 8000, "Employee salary"
    )

    assert rent_id > 0
    assert electricity_id > 0
    assert salary_id > 0

    # Get all expenses
    expenses = service.get_all_expenses()
    print("ALL EXPENSES:", expenses)

    assert len(expenses) == 3

    # Check expense summary
    summary = service.get_expense_summary()
    print("EXPENSE SUMMARY:", summary)

    assert summary["total_expenses"] == 14200
    assert summary["total_entries"] == 3

    category_totals = {
        item["category"]: item["total_amount"]
        for item in summary["categories"]
    }

    assert category_totals["Rent"] == 5000
    assert category_totals["Electricity"] == 1200
    assert category_totals["Salary"] == 8000

    # Negative amount validation
    try:
        service.add_expense("Rent", -500)
        raise AssertionError("Negative expense was accepted")
    except ValueError:
        print("NEGATIVE AMOUNT BLOCKED")

    # Invalid category validation
    try:
        service.add_expense("Unknown", 500)
        raise AssertionError("Invalid category was accepted")
    except ValueError:
        print("INVALID CATEGORY BLOCKED")

    print("\nALL EXPENSE TESTS PASSED!")

finally:
    db.get_connection = original_db_connection
    service.get_connection = original_service_connection

    if temp_path.exists():
        temp_path.unlink()
