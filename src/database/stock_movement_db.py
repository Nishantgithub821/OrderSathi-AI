
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "ordersathi.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_stock_movement_table():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS stock_movements (
                movement_id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_name TEXT NOT NULL,
                movement_type TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                previous_stock INTEGER NOT NULL,
                new_stock INTEGER NOT NULL,
                reason TEXT,
                reference_id TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()

    finally:
        connection.close()


def record_stock_movement_with_cursor(
    cursor,
    product_name,
    movement_type,
    quantity,
    previous_stock,
    new_stock,
    reason=None,
    reference_id=None
):
    cursor.execute("""
        INSERT INTO stock_movements (
            product_name,
            movement_type,
            quantity,
            previous_stock,
            new_stock,
            reason,
            reference_id
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        product_name,
        movement_type,
        quantity,
        previous_stock,
        new_stock,
        reason,
        reference_id
    ))


def get_stock_movement_history(product_name=None, limit=100):
    initialize_stock_movement_table()

    connection = get_connection()
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()

        if product_name:
            cursor.execute("""
                SELECT *
                FROM stock_movements
                WHERE LOWER(TRIM(product_name)) = LOWER(TRIM(?))
                ORDER BY movement_id DESC
                LIMIT ?
            """, (product_name, limit))
        else:
            cursor.execute("""
                SELECT *
                FROM stock_movements
                ORDER BY movement_id DESC
                LIMIT ?
            """, (limit,))

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()
