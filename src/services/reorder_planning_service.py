
import pandas as pd

from pathlib import Path
from src.services.supplier_service import compare_suppliers


BASE_DIR = Path(__file__).resolve().parents[2]
SUPPLIER_FILE = BASE_DIR / "data" / "raw" / "suppliers.csv"


def get_supplier_aware_reorder_plan(product_name, suggested_quantity):
    product_name = str(product_name).strip()

    if not product_name:
        raise ValueError("Product name is required")

    try:
        suggested_quantity = int(suggested_quantity)
    except (ValueError, TypeError):
        raise ValueError("Suggested quantity must be a whole number")

    if suggested_quantity <= 0:
        raise ValueError("Suggested quantity must be greater than zero")

    if not SUPPLIER_FILE.exists():
        return {
            "success": False,
            "message": "Supplier data file not found."
        }

    suppliers = pd.read_csv(SUPPLIER_FILE)

    required_columns = {
        "supplier_name",
        "product_name",
        "price_per_bag",
        "min_order"
    }

    if not required_columns.issubset(suppliers.columns):
        return {
            "success": False,
            "message": "Supplier data is missing required columns."
        }

    suppliers["product_name"] = (
        suppliers["product_name"].astype(str).str.strip().str.lower()
    )

    matching = suppliers[
        suppliers["product_name"] == product_name.lower()
    ].copy()

    if matching.empty:
        return {
            "success": False,
            "message": f"No suppliers found for {product_name}."
        }

    matching["min_order"] = pd.to_numeric(
        matching["min_order"], errors="coerce"
    )

    matching = matching.dropna(subset=["min_order"])
    matching = matching[matching["min_order"] > 0]

    if matching.empty:
        return {
            "success": False,
            "message": "No valid supplier minimum order found."
        }

    minimum_available_order = int(matching["min_order"].min())

    recommended_quantity = max(
        suggested_quantity,
        minimum_available_order
    )

    comparison = compare_suppliers(
        product_name,
        recommended_quantity
    )

    if not comparison.get("success"):
        return comparison

    return {
        "success": True,
        "product": product_name,
        "original_suggestion": suggested_quantity,
        "recommended_quantity": recommended_quantity,
        "adjusted_for_minimum_order": (
            recommended_quantity > suggested_quantity
        ),
        "suppliers": comparison["suppliers"],
        "best_supplier": comparison["suppliers"][0]
    }
