
import sqlite3
from pathlib import Path

from src.database.inventory_db import initialize_inventory
from src.database.stock_movement_db import (
    initialize_stock_movement_table,
    record_stock_movement_with_cursor
)

BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "ordersathi.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_purchase_table():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS purchases (
                purchase_id INTEGER PRIMARY KEY AUTOINCREMENT,
                supplier_name TEXT,
                product_name TEXT,
                quantity INTEGER,
                price_per_bag REAL,
                total_amount REAL,
                purchase_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        columns = [
            row[1]
            for row in cursor.execute(
                "PRAGMA table_info(purchases)"
            ).fetchall()
        ]

        # One-time migration: archive existing records.
        if "is_archived" not in columns:
            cursor.execute("""
                ALTER TABLE purchases
                ADD COLUMN is_archived INTEGER NOT NULL DEFAULT 0
            """)

            cursor.execute("""
                UPDATE purchases
                SET is_archived = 1
            """)

        connection.commit()

    finally:
        connection.close()


def save_purchase(supplier, product, quantity, price):
    try:
        quantity = int(quantity)
        price = float(price)
    except (ValueError, TypeError):
        raise ValueError("Quantity and price must be valid numbers")

    if quantity <= 0 or price <= 0:
        raise ValueError("Quantity and price must be positive")

    supplier = str(supplier).strip()
    product = str(product).strip()

    if not supplier or not product:
        raise ValueError("Supplier and product are required")

    initialize_inventory()
    initialize_purchase_table()
    initialize_stock_movement_table()

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT stock
            FROM inventory
            WHERE LOWER(TRIM(product_name)) = LOWER(TRIM(?))
        """, (product,))

        row = cursor.fetchone()

        if row is None:
            raise ValueError(f"Inventory product not found: {product}")

        previous_stock = int(row[0])
        new_stock = previous_stock + quantity

        cursor.execute("""
            UPDATE inventory
            SET stock = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE LOWER(TRIM(product_name)) = LOWER(TRIM(?))
        """, (new_stock, product))

        if cursor.rowcount != 1:
            raise ValueError(f"Inventory product not found: {product}")

        cursor.execute("""
            INSERT INTO purchases (
                supplier_name,
                product_name,
                quantity,
                price_per_bag,
                total_amount,
                is_archived
            )
            VALUES (?, ?, ?, ?, ?, 0)
        """, (
            supplier,
            product,
            quantity,
            price,
            quantity * price
        ))

        purchase_id = cursor.lastrowid

        record_stock_movement_with_cursor(
            cursor,
            product,
            "purchase",
            quantity,
            previous_stock,
            new_stock,
            "Supplier purchase",
            str(purchase_id)
        )

        connection.commit()
        return purchase_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_purchase_history(include_archived=False):
    initialize_purchase_table()

    connection = get_connection()
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()

        if include_archived:
            cursor.execute("""
                SELECT *
                FROM purchases
                ORDER BY purchase_id DESC
            """)
        else:
            cursor.execute("""
                SELECT *
                FROM purchases
                WHERE is_archived = 0
                ORDER BY purchase_id DESC
            """)

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


def get_all_purchase_history():
    return get_purchase_history(include_archived=True)
