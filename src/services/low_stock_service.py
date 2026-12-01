
from src.database.db import get_connection


def get_low_stock_products():
    """Return products whose stock is at or below reorder level."""

    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT product_name, stock, reorder_level
            FROM inventory
            WHERE stock <= reorder_level
            ORDER BY stock ASC, product_name ASC
        """)

        products = []

        for row in cursor.fetchall():
            product_name, stock, reorder_level = row
            stock = int(stock)
            reorder_level = int(reorder_level)

            products.append({
                "product_name": product_name,
                "current_stock": stock,
                "reorder_level": reorder_level,
                "shortage": max(reorder_level - stock, 0)
            })

        return products

    finally:
        connection.close()


def get_reorder_suggestions():
    """Suggest enough quantity to reach twice the reorder level."""

    low_stock_products = get_low_stock_products()
    suggestions = []

    for product in low_stock_products:
        current_stock = product["current_stock"]
        reorder_level = product["reorder_level"]

        target_stock = reorder_level * 2
        suggested_quantity = max(target_stock - current_stock, 0)

        if current_stock <= 0:
            priority = "Critical"
        elif current_stock <= reorder_level / 2:
            priority = "High"
        else:
            priority = "Normal"

        suggestions.append({
            **product,
            "target_stock": target_stock,
            "suggested_quantity": suggested_quantity,
            "priority": priority
        })

    priority_order = {
        "Critical": 0,
        "High": 1,
        "Normal": 2
    }

    suggestions.sort(
        key=lambda item: (
            priority_order[item["priority"]],
            item["current_stock"]
        )
    )

    return suggestions


def update_reorder_level(product_name, new_level):
    """Update the minimum stock level for a product."""

    product_name = str(product_name).strip()

    if not product_name:
        raise ValueError("Product name is required")

    try:
        new_level = int(new_level)
    except (ValueError, TypeError):
        raise ValueError("Reorder level must be a whole number")

    if new_level < 0:
        raise ValueError("Reorder level cannot be negative")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE inventory
            SET reorder_level = ?, updated_at = CURRENT_TIMESTAMP
            WHERE LOWER(TRIM(product_name)) = LOWER(TRIM(?))
        """, (new_level, product_name))

        if cursor.rowcount == 0:
            raise ValueError(f"Product not found: {product_name}")

        connection.commit()

        return {
            "success": True,
            "product_name": product_name,
            "reorder_level": new_level
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
