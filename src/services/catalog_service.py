
import csv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data" / "raw"

CATEGORY_FILE = DATA_DIR / "shop_categories.csv"
PRODUCT_FILE = DATA_DIR / "shop_products.csv"


def load_categories():
    """Load all active shop categories."""
    with open(CATEGORY_FILE, "r", encoding="utf-8-sig", newline="") as file:
        categories = list(csv.DictReader(file))

    return [
        category for category in categories
        if category.get("is_active", "1").strip() == "1"
    ]


def load_catalog_products():
    """Load active products from the catalog."""
    with open(PRODUCT_FILE, "r", encoding="utf-8-sig", newline="") as file:
        products = list(csv.DictReader(file))

    return [
        product for product in products
        if product.get("is_active", "1").strip() == "1"
    ]


def get_products_by_category(category_id):
    products = load_catalog_products()

    return [
        product for product in products
        if product.get("category_id", "").strip() == category_id
    ]


def search_catalog_products(query):
    query = query.lower().strip()

    if not query:
        return []

    results = []

    for product in load_catalog_products():
        name = product.get("product_name", "").lower()
        aliases = product.get("aliases", "").lower()

        if query in name or query in aliases:
            results.append(product)

    return results


def validate_catalog():
    """Check missing IDs, duplicate IDs and invalid categories."""
    categories = load_categories()
    products = load_catalog_products()

    category_ids = {
        category["category_id"].strip()
        for category in categories
    }

    product_ids = set()
    errors = []

    for product in products:
        product_id = product.get("product_id", "").strip()
        category_id = product.get("category_id", "").strip()

        if not product_id:
            errors.append("Product has a missing ID.")
        elif product_id in product_ids:
            errors.append(f"Duplicate product ID: {product_id}")
        else:
            product_ids.add(product_id)

        if category_id not in category_ids:
            errors.append(
                f"{product_id}: Unknown category ID {category_id}"
            )

    return errors
