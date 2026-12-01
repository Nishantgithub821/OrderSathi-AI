
import sqlite3
import tempfile
from pathlib import Path

from src.services import low_stock_service as service


temp_file = tempfile.NamedTemporaryFile(
    suffix=".db",
    delete=False
)
temp_path = Path(temp_file.name)
temp_file.close()

original_connection = service.get_connection


def temporary_connection():
    return sqlite3.connect(temp_path)


try:
    service.get_connection = temporary_connection

    # Create isolated inventory table
    connection = temporary_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE inventory (
            product_name TEXT PRIMARY KEY,
            stock INTEGER NOT NULL DEFAULT 0,
            reorder_level INTEGER NOT NULL DEFAULT 10,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.executemany("""
        INSERT INTO inventory (product_name, stock, reorder_level)
        VALUES (?, ?, ?)
    """, [
        ("Tata Salt", 0, 10),
        ("Parle-G Biscuit", 4, 10),
        ("Maggi Noodles", 8, 10),
        ("Amul Butter", 20, 10)
    ])

    connection.commit()
    connection.close()

    # Test low stock detection
    low_stock = service.get_low_stock_products()
    print("LOW STOCK PRODUCTS:", low_stock)

    assert len(low_stock) == 3

    low_stock_names = {
        item["product_name"] for item in low_stock
    }

    assert "Tata Salt" in low_stock_names
    assert "Parle-G Biscuit" in low_stock_names
    assert "Maggi Noodles" in low_stock_names
    assert "Amul Butter" not in low_stock_names

    # Test reorder suggestions
    suggestions = service.get_reorder_suggestions()
    print("\nREORDER SUGGESTIONS:", suggestions)

    suggestion_map = {
        item["product_name"]: item
        for item in suggestions
    }

    tata = suggestion_map["Tata Salt"]
    parle = suggestion_map["Parle-G Biscuit"]
    maggi = suggestion_map["Maggi Noodles"]

    assert tata["priority"] == "Critical"
    assert tata["suggested_quantity"] == 20

    assert parle["priority"] == "High"
    assert parle["suggested_quantity"] == 16

    assert maggi["priority"] == "Normal"
    assert maggi["suggested_quantity"] == 12

    assert suggestions[0]["priority"] == "Critical"

    # Test reorder level update
    result = service.update_reorder_level("Maggi Noodles", 15)
    print("\nREORDER LEVEL UPDATE:", result)

    assert result["success"] is True
    assert result["reorder_level"] == 15

    updated = service.get_low_stock_products()
    maggi_updated = next(
        item for item in updated
        if item["product_name"] == "Maggi Noodles"
    )

    assert maggi_updated["reorder_level"] == 15
    assert maggi_updated["shortage"] == 7

    # Test invalid reorder level
    try:
        service.update_reorder_level("Maggi Noodles", -5)
        raise AssertionError("Negative reorder level was accepted")
    except ValueError:
        print("NEGATIVE REORDER LEVEL BLOCKED")

    # Test invalid product
    try:
        service.update_reorder_level("Unknown Product", 10)
        raise AssertionError("Unknown product was accepted")
    except ValueError:
        print("UNKNOWN PRODUCT BLOCKED")

    # Test invalid number
    try:
        service.update_reorder_level("Maggi Noodles", "abc")
        raise AssertionError("Invalid reorder level was accepted")
    except ValueError:
        print("INVALID REORDER LEVEL BLOCKED")

    print("\nALL LOW STOCK TESTS PASSED!")
        # Edge case: stock exactly equals reorder level
    connection = temporary_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO inventory (product_name, stock, reorder_level)
        VALUES ('Fortune Oil', 10, 10)
    """)

    connection.commit()
    connection.close()

    edge_products = service.get_low_stock_products()

    fortune = next(
        item for item in edge_products
        if item["product_name"] == "Fortune Oil"
    )

    assert fortune["current_stock"] == 10
    assert fortune["shortage"] == 0

    print("EXACT REORDER LEVEL TEST PASSED")

finally:
    service.get_connection = original_connection

    if temp_path.exists():
        temp_path.unlink()
