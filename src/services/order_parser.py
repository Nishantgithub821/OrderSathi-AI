
import re
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

PRODUCT_FILE = BASE_DIR / "data" / "raw" / "products.csv"
SUPPLIER_FILE = BASE_DIR / "data" / "raw" / "suppliers.csv"


def load_product_aliases():
    aliases = {}

    # Load retail products and their aliases
    if PRODUCT_FILE.exists():
        products = pd.read_csv(PRODUCT_FILE)

        for _, row in products.iterrows():
            product_name = str(row["product_name"]).strip()

            aliases[product_name.lower()] = product_name

            product_aliases = str(row.get("aliases", ""))

            for alias in product_aliases.split("|"):
                alias = alias.strip().lower()

                if alias:
                    aliases[alias] = product_name

    # Load supplier products
    if SUPPLIER_FILE.exists():
        suppliers = pd.read_csv(SUPPLIER_FILE)

        for product_name in suppliers["product_name"].dropna().unique():
            product_name = str(product_name).strip()

            aliases[product_name.lower()] = product_name

    # Extra commonly used product names
    aliases["feed"] = "Cattle Feed"
    aliases["pashu aahar"] = "Cattle Feed"
    aliases["oil cake"] = "Khal"

    return aliases


def parse_order_message(message):
    if not message or not message.strip():
        return {
            "success": False,
            "items": [],
            "errors": ["Message is empty"]
        }

    aliases = load_product_aliases()

    # Match longer product names first
    sorted_aliases = sorted(
        aliases.keys(),
        key=len,
        reverse=True
    )

    # Split message into separate order items
    segments = re.split(
        r",|\n|\band\b|\baur\b",
        message.lower()
    )

    parsed_items = []
    errors = []

    for segment in segments:
        segment = segment.strip()

        if not segment:
            continue

        # Find quantity at the beginning
        quantity_match = re.match(
            r"^\s*(\d+)\s*",
            segment
        )

        if not quantity_match:
            errors.append(
                f"Quantity missing in: {segment}"
            )
            continue

        quantity = int(quantity_match.group(1))

        if quantity <= 0:
            errors.append(
                f"Invalid quantity in: {segment}"
            )
            continue

        # Remove quantity from segment
        product_text = segment[
            quantity_match.end():
        ]

        # Remove common units
        product_text = re.sub(
            r"\b(bags?|kg|kgs|kilograms?|"
            r"boxes?|box|packets?|packet|"
            r"packs?|pieces?|pcs)\b",
            " ",
            product_text
        )

        product_text = re.sub(
            r"\s+",
            " ",
            product_text
        ).strip()

        matched_product = None

        for alias in sorted_aliases:
            pattern = r"\b" + re.escape(alias) + r"\b"

            if re.search(pattern, product_text):
                matched_product = aliases[alias]
                break

        if matched_product is None:
            errors.append(
                f"Product not recognized: {product_text}"
            )
            continue

        parsed_items.append({
            "product_name": matched_product,
            "quantity": quantity
        })

    return {
        "success": len(parsed_items) > 0 and len(errors) == 0,
        "items": parsed_items,
        "errors": errors
    }
