
import sqlite3
import uuid
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "ordersathi.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_shop_inventory():

    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS shop_inventory (
                product_id TEXT PRIMARY KEY,
                category_id TEXT,
                product_name TEXT NOT NULL,
                aliases TEXT DEFAULT '',
                unit TEXT DEFAULT 'piece',
                selling_price REAL DEFAULT 0,
                stock REAL DEFAULT 0,
                added_at TEXT
            )
        """)

        columns = {
            row[1]
            for row in conn.execute(
                "PRAGMA table_info(shop_inventory)"
            ).fetchall()
        }

        migrations = {
            "category_id": "TEXT",
            "aliases": "TEXT DEFAULT ''",
            "unit": "TEXT DEFAULT 'piece'",
            "selling_price": "REAL DEFAULT 0",
            "stock": "REAL DEFAULT 0",
            "added_at": "TEXT",
        }

        for column, definition in migrations.items():
            if column not in columns:
                conn.execute(
                    f"ALTER TABLE shop_inventory ADD COLUMN {column} {definition}"
                )

        conn.commit()


def add_product_to_shop(product, selling_price=None, stock=None):

    initialize_shop_inventory()

    product_name = str(
        product.get("product_name", "")
    ).strip()

    if not product_name:
        raise ValueError("Product name is required.")

    product_id = product.get("product_id") or (
        "CUSTOM-" + uuid.uuid4().hex[:10].upper()
    )

    category_id = product.get("category_id", "")
    aliases = product.get("aliases", "")
    unit = product.get("unit", "piece")

    if selling_price is None:
        selling_price = product.get("selling_price", 0)

    stock_provided = (
        stock is not None or "stock" in product
    )

    if stock is None:
        stock = product.get("stock", 0)

    selling_price = float(selling_price or 0)
    stock = float(stock or 0)

    with get_connection() as conn:

        # Check whether this product already exists.
        existing = conn.execute("""
            SELECT product_id
            FROM shop_inventory
            WHERE LOWER(product_name) = LOWER(?)
            LIMIT 1
        """, (product_name,)).fetchone()

        if existing:

            existing_id = existing[0]

            # Update existing product without resetting stock.
            conn.execute("""
                UPDATE shop_inventory
                SET category_id = ?,
                    aliases = ?,
                    unit = ?,
                    selling_price = ?
                WHERE product_id = ?
            """, (
                category_id,
                aliases,
                unit,
                selling_price,
                existing_id,
            ))

            if stock_provided:
                conn.execute("""
                    UPDATE shop_inventory
                    SET stock = ?
                    WHERE product_id = ?
                """, (stock, existing_id))

        else:

            # Insert new product.
            conn.execute("""
                INSERT INTO shop_inventory (
                    product_id,
                    category_id,
                    product_name,
                    aliases,
                    unit,
                    selling_price,
                    stock,
                    added_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                product_id,
                category_id,
                product_name,
                aliases,
                unit,
                selling_price,
                stock,
                datetime.now().isoformat(timespec="seconds"),
            ))

        # Make sure the product exists in the main inventory.
        conn.execute("""
            INSERT OR IGNORE INTO inventory (
                product_name,
                stock
            )
            VALUES (?, ?)
        """, (product_name, stock))

        # Only change main stock when explicitly provided.
        if stock_provided:
            conn.execute("""
                UPDATE inventory
                SET stock = ?
                WHERE product_name = ?
            """, (stock, product_name))

        conn.commit()

    return product_id


def create_custom_product(
    category_id,
    product_name,
    unit,
    selling_price,
    stock,
):

    product = {
        "product_id": "CUSTOM-" + uuid.uuid4().hex[:10].upper(),
        "category_id": category_id,
        "product_name": product_name.strip(),
        "aliases": "",
        "unit": unit,
        "selling_price": selling_price,
        "stock": stock,
    }

    return add_product_to_shop(product)


def get_shop_inventory():

    initialize_shop_inventory()

    with get_connection() as conn:

        conn.row_factory = sqlite3.Row

        rows = conn.execute("""
            SELECT *
            FROM shop_inventory
            ORDER BY category_id, product_name
        """).fetchall()

    return [dict(row) for row in rows]
