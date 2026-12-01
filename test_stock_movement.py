
import sqlite3
import tempfile
from pathlib import Path

import src.database.stock_movement_db as movement_db


def test_stock_movement():
    temp_dir = tempfile.TemporaryDirectory()
    test_db = Path(temp_dir.name) / "test.db"

    original_connection = movement_db.get_connection

    def test_connection():
        return sqlite3.connect(test_db)

    movement_db.get_connection = test_connection

    try:
        movement_db.initialize_stock_movement_table()

        purchase_id = movement_db.record_stock_movement(
            "Khal", "purchase", 10, 0, 10,
            "Supplier purchase"
        )

        sale_id = movement_db.record_stock_movement(
            "Khal", "sale", 3, 10, 7,
            "Customer sale"
        )

        history = movement_db.get_stock_movement_history("Khal")

        assert purchase_id > 0
        assert sale_id > 0
        assert len(history) == 2
        assert history[0]["new_stock"] == 7
        assert history[1]["new_stock"] == 10

        print("Purchase and sale history: PASSED")

        try:
            movement_db.record_stock_movement(
                "Khal", "sale", 5, 7, 5
            )
        except ValueError:
            print("Invalid stock movement validation: PASSED")
        else:
            raise AssertionError("Invalid movement was accepted")

        print("\nALL STOCK MOVEMENT TESTS PASSED!")

    finally:
        movement_db.get_connection = original_connection
        temp_dir.cleanup()


if __name__ == "__main__":
    test_stock_movement()
