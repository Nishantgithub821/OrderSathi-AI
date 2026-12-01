
import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

DB_PATH = BASE_DIR / "ordersathi.db"
PRODUCT_FILE = BASE_DIR / "data" / "raw" / "products.csv"
SUPPLIER_FILE = BASE_DIR / "data" / "raw" / "suppliers.csv"


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_inventory():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS inventory (
                product_name TEXT PRIMARY KEY,
                stock INTEGER NOT NULL DEFAULT 0,
                reorder_level INTEGER NOT NULL DEFAULT 10,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Add products from product catalog
        if PRODUCT_FILE.exists():
            products = pd.read_csv(PRODUCT_FILE)

            for _, product in products.iterrows():
                cursor.execute("""
                    INSERT OR IGNORE INTO inventory
                    (product_name, stock)
                    VALUES (?, ?)
                """, (
                    str(product["product_name"]),
                    int(product["stock"])
                ))

        # Add supplier products with initial stock zero
        if SUPPLIER_FILE.exists():
            suppliers = pd.read_csv(SUPPLIER_FILE)

            for product_name in suppliers["product_name"].dropna().unique():
                cursor.execute("""
                    INSERT OR IGNORE INTO inventory
                    (product_name, stock)
                    VALUES (?, 0)
                """, (str(product_name),))

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def add_stock(product_name, quantity):
    if quantity <= 0:
        raise ValueError("Quantity must be positive")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE inventory
            SET stock = stock + ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE LOWER(product_name) = LOWER(?)
        """, (quantity, product_name))

        if cursor.rowcount == 0:
            raise ValueError("Product not found in inventory")

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def reduce_stock(product_name, quantity):
    if quantity <= 0:
        raise ValueError("Quantity must be positive")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE inventory
            SET stock = stock - ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE LOWER(product_name) = LOWER(?)
            AND stock >= ?
        """, (quantity, product_name, quantity))

        if cursor.rowcount == 0:
            raise ValueError(
                "Product not found or insufficient stock"
            )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_inventory():
    connection = get_connection()
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM inventory
            ORDER BY product_name
        """)

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()
