
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
SUPPLIER_FILE = BASE_DIR / "data" / "raw" / "suppliers.csv"


def compare_suppliers(product_name, quantity):
    suppliers = pd.read_csv(SUPPLIER_FILE)

    product_name = product_name.lower().strip()

    results = suppliers[
        suppliers["product_name"].str.lower() == product_name
    ]

    # Filter suppliers whose minimum order is satisfied
    results = results[results["min_order"] <= quantity]

    if results.empty:
        return {
            "success": False,
            "message": "No supplier found for this quantity."
        }

    results = results.copy()
    results["total_cost"] = (
        results["price_per_bag"] * quantity
    )

    results = results.sort_values("total_cost")

    return {
        "success": True,
        "product": product_name,
        "quantity": quantity,
        "suppliers": results.to_dict(orient="records")
    }
