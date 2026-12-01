
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "ordersathi.db"

def run_tests():
    print("\n===== OrderSathi AI Database Testing =====\n")

    if not DB_PATH.exists():
        print("FAIL: ordersathi.db not found")
        return

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()

    passed = 0
    failed = 0

    def check(name, condition, details=""):
        nonlocal passed, failed

        if condition:
            passed += 1
            print(f"PASS: {name} {details}")
        else:
            failed += 1
            print(f"FAIL: {name} {details}")

    # 1. Database integrity
    integrity = cursor.execute(
        "PRAGMA integrity_check"
    ).fetchone()[0]

    check(
        "Database integrity",
        integrity == "ok",
        f"({integrity})"
    )

    # 2. List all tables
    tables = [
        row["name"]
        for row in cursor.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type='table'
            AND name NOT LIKE 'sqlite_%'
        """).fetchall()
    ]

    print("\nTables found:")
    for table in tables:
        print(" -", table)

    check("Database has tables", len(tables) > 0)

    # 3. Purchase table check
    if "purchases" in tables:
        purchase_columns = [
            row["name"]
            for row in cursor.execute(
                "PRAGMA table_info(purchases)"
            ).fetchall()
        ]

        check(
            "Purchase table exists",
            "purchase_id" in purchase_columns
        )

        purchase_count = cursor.execute(
            "SELECT COUNT(*) FROM purchases"
        ).fetchone()[0]

        print("Total purchase records:", purchase_count)

        if "is_archived" in purchase_columns:
            archived = cursor.execute(
                "SELECT COUNT(*) FROM purchases WHERE is_archived=1"
            ).fetchone()[0]

            active = cursor.execute(
                "SELECT COUNT(*) FROM purchases WHERE is_archived=0"
            ).fetchone()[0]

            print("Archived purchases:", archived)
            print("Active purchases:", active)

        # Check purchase amounts
        if "total_amount" in purchase_columns:
            invalid_amounts = cursor.execute("""
                SELECT COUNT(*)
                FROM purchases
                WHERE total_amount IS NULL
                OR total_amount < 0
            """).fetchone()[0]

            check(
                "Purchase amounts valid",
                invalid_amounts == 0,
                f"(invalid: {invalid_amounts})"
            )
    else:
        check("Purchase table exists", False)

    # 4. Stock movement table check
    if "stock_movements" in tables:
        movement_columns = [
            row["name"]
            for row in cursor.execute(
                "PRAGMA table_info(stock_movements)"
            ).fetchall()
        ]

        movement_count = cursor.execute(
            "SELECT COUNT(*) FROM stock_movements"
        ).fetchone()[0]

        print("\nTotal stock movements:", movement_count)

        check(
            "Stock movement table exists",
            "movement_id" in movement_columns
        )

        # Show movement types
        if "movement_type" in movement_columns:
            types = cursor.execute("""
                SELECT movement_type, COUNT(*) AS total
                FROM stock_movements
                GROUP BY movement_type
            """).fetchall()

            print("\nMovement types:")
            for row in types:
                print(f" - {row['movement_type']}: {row['total']}")

    else:
        check("Stock movement table exists", False)

    # 5. Show inventory-related table schemas
    print("\n===== Inventory / Order Tables =====")

    for table in tables:
        if any(word in table.lower() for word in [
            "inventory", "order", "product", "stock"
        ]):
            columns = [
                row["name"]
                for row in cursor.execute(
                    f'PRAGMA table_info("{table}")'
                ).fetchall()
            ]

            print(f"\n{table}:")
            print(", ".join(columns))

    connection.close()

    print("\n===== TEST SUMMARY =====")
    print("Passed:", passed)
    print("Failed:", failed)

    if failed == 0:
        print("Database checks completed successfully.")
    else:
        print("Please review the failed checks.")


if __name__ == "__main__":
    run_tests()

