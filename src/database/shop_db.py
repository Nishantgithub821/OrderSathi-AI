
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "ordersathi.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_shop_categories():
    """Create a table for the shop's selected categories."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS shop_categories (
                category_id TEXT PRIMARY KEY,
                category_name TEXT NOT NULL,
                selected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_shop_categories(category_ids):
    """Save multiple selected categories."""
    from src.services.catalog_service import load_categories

    available = {
        category["category_id"]: category["category_name"]
        for category in load_categories()
    }

    selected = set(category_ids)

    invalid = selected - set(available)
    if invalid:
        raise ValueError(f"Unknown category IDs: {invalid}")

    with get_connection() as conn:
        conn.execute("DELETE FROM shop_categories")

        conn.executemany(
            """
            INSERT INTO shop_categories (category_id, category_name)
            VALUES (?, ?)
            """,
            [
                (category_id, available[category_id])
                for category_id in selected
            ]
        )


def get_shop_categories():
    """Return categories selected by the shop."""
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT category_id, category_name
            FROM shop_categories
            ORDER BY category_name
        """).fetchall()

    return [
        {"category_id": row[0], "category_name": row[1]}
        for row in rows
    ]
