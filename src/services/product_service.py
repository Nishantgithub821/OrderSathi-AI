
import sqlite3
import pandas as pd

from pathlib import Path
from src.database.shop_inventory_db import get_shop_inventory

BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "ordersathi.db"
PRODUCT_FILE = BASE_DIR / "data" / "raw" / "products.csv"


def load_products():
    """Load legacy and shop-added products into one catalog."""

    products = []

    # Load existing CSV products
    if PRODUCT_FILE.exists():
        try:
            df = pd.read_csv(PRODUCT_FILE).fillna("")

            for _, row in df.iterrows():
                products.append({
                    "product_id": str(row.get("product_id", "")),
                    "product_name": str(row.get("product_name", "")).strip(),
                    "aliases": str(row.get("aliases", "")),
                    "category": str(row.get("category", "")),
                    "unit": str(row.get("unit", "piece")),
                    "price": float(row.get("price", 0) or 0),
                })
        except Exception as e:
            print(f"CSV product loading error: {e}")

    # Load products added by shop owner
    try:
        shop_products = get_shop_inventory()

        for product in shop_products:
            products.append({
                "product_id": str(product.get("product_id", "")),
                "product_name": str(product.get("product_name", "")).strip(),
                "aliases": str(product.get("aliases", "")),
                "category": str(product.get("category_id", "")),
                "unit": str(product.get("unit", "piece")),
                "price": float(product.get("selling_price", 0) or 0),
            })
    except Exception as e:
        print(f"Shop inventory loading error: {e}")

    # Remove duplicate product names (shop product takes priority)
    unique_products = {}

    for product in products:
        name = product["product_name"].strip().lower()

        if name:
            unique_products[name] = product

    return pd.DataFrame(
        list(unique_products.values()),
        columns=[
            "product_id",
            "product_name",
            "aliases",
            "category",
            "unit",
            "price",
        ],
    )


def search_product(product_name):
    """Find a product using its name or aliases."""

    products = load_products()

    if products.empty:
        return None

    query = str(product_name).strip().lower()

    for _, product in products.iterrows():
        name = str(product["product_name"]).lower()
        aliases = str(product["aliases"]).lower().split("|")

        if query == name or query in [a.strip() for a in aliases]:
            return product.to_dict()

    return None


def check_stock(product_name):
    """Get current stock from the main inventory table."""

    conn = sqlite3.connect(DB_PATH)

    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT stock
            FROM inventory
            WHERE LOWER(product_name) = LOWER(?)
            LIMIT 1
            """,
            (product_name,),
        )

        result = cursor.fetchone()

        if result:
            return int(result[0])

        return 0

    finally:
        conn.close()
