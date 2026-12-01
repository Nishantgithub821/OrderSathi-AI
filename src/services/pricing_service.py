
import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]
PRODUCT_FILE = BASE_DIR / "data" / "raw" / "products.csv"


def load_product_prices():
    """Load products and their current selling prices."""
    products = pd.read_csv(PRODUCT_FILE)
    return products[["product_id", "product_name", "price"]]


def update_selling_price(product_name, new_price):
    """Update a product's selling price in products.csv."""

    product_name = str(product_name).strip()
    
    try:
        new_price = float(new_price)
    except (ValueError, TypeError):
        return {
            "success": False,
            "message": "Price must be a valid number."
        }

    if new_price <= 0:
        return {
            "success": False,
            "message": "Selling price must be greater than zero."
        }

    products = pd.read_csv(PRODUCT_FILE)

    matches = (
        products["product_name"]
        .str.lower()
        .str.strip()
        == product_name.lower()
    )

    if not matches.any():
        return {
            "success": False,
            "message": f"Product not found: {product_name}"
        }

    products.loc[matches, "price"] = new_price
    products.to_csv(PRODUCT_FILE, index=False)

    return {
        "success": True,
        "product": product_name,
        "price": new_price,
        "message": "Selling price updated successfully."
    }
