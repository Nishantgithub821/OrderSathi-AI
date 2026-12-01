
import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "ordersathi.db"
PRODUCT_FILE = BASE_DIR / "data" / "raw" / "products.csv"


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_inventory():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS inventory (
            product_name TEXT PRIMARY KEY,
            stock INTEGER NOT NULL DEFAULT 0,
            reorder_level INTEGER NOT NULL DEFAULT 10,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    products = pd.read_csv(PRODUCT_FILE)

    for _, product in products.iterrows():
        cursor.execute("""
            INSERT OR IGNORE INTO inventory
            (product_name, stock)
            VALUES (?, ?)
        """, (
            product["product_name"],
            int(product["stock"])
        ))

    connection.commit()
    connection.close()


def add_stock(product_name, quantity):
    if quantity <= 0:
        raise ValueError("Quantity must be positive")

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE inventory
        SET stock = stock + ?,
            updated_at = CURRENT_TIMESTAMP
        WHERE product_name = ?
    """, (quantity, product_name))

    if cursor.rowcount == 0:
        connection.close()
        raise ValueError("Product not found")

    connection.commit()
    connection.close()


def reduce_stock(product_name, quantity):
    if quantity <= 0:
        raise ValueError("Quantity must be positive")

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE inventory
        SET stock = stock - ?,
            updated_at = CURRENT_TIMESTAMP
        WHERE product_name = ?
        AND stock >= ?
    """, (quantity, product_name, quantity))

    if cursor.rowcount == 0:
        connection.close()
        raise ValueError("Product not found or insufficient stock")

    connection.commit()
    connection.close()


def get_inventory():
    connection = get_connection()
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM inventory ORDER BY product_name")
        return [dict(row) for row in cursor.fetchall()]
    finally:
        connection.close()
