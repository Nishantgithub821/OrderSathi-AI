
from src.services.product_service import search_product
from src.database.inventory_db import initialize_inventory, get_inventory


def create_order(order_items):
    initialize_inventory()
    inventory = get_inventory()

    stock_map = {
        item["product_name"].strip().lower(): int(item["stock"])
        for item in inventory
    }

    errors = []
    combined_items = {}

    # Combine duplicate products and add their quantities
    for item in order_items:
        product_name = str(item.get("product_name", "")).strip()

        try:
            quantity = int(item.get("quantity", 0))
        except (ValueError, TypeError):
            errors.append(f"Invalid quantity for {product_name}")
            continue

        if not product_name or quantity <= 0:
            errors.append(f"Invalid product or quantity: {product_name}")
            continue

        key = product_name.lower()

        if key in combined_items:
            combined_items[key]["quantity"] += quantity
        else:
            combined_items[key] = {
                "product_name": product_name,
                "quantity": quantity
            }

    order_details = []
    total_amount = 0

    # Validate and calculate every product
    for item in combined_items.values():
        product_name = item["product_name"]
        quantity = item["quantity"]

        product = search_product(product_name)

        if product is None:
            errors.append(f"{product_name} not found in product catalog.")
            continue

        actual_name = product["product_name"]
        price = float(product["price"])

        if price <= 0:
            errors.append(
                f"Please set a valid selling price for {actual_name}."
            )
            continue

        current_stock = stock_map.get(actual_name.strip().lower(), 0)

        if quantity > current_stock:
            errors.append(
                f"Insufficient stock for {actual_name}. "
                f"Available: {current_stock}, Requested: {quantity}"
            )
            continue

        subtotal = round(price * quantity, 2)

        order_details.append({
            "product": actual_name,
            "quantity": quantity,
            "price": price,
            "subtotal": subtotal,
            "stock_available": current_stock
        })

        total_amount += subtotal

    return {
        "success": len(errors) == 0 and len(order_details) > 0,
        "items": order_details,
        "total_amount": round(total_amount, 2),
        "errors": errors
    }
