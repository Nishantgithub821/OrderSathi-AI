import sqlite3
from pathlib import Path

from src.database.inventory_db import initialize_inventory


BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "ordersathi.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_database():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                order_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT,
                total_amount REAL,
                status TEXT DEFAULT 'Pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS order_items (
                item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER,
                product_name TEXT,
                quantity INTEGER,
                price REAL,
                subtotal REAL,
                FOREIGN KEY (order_id)
                    REFERENCES orders(order_id)
            )
        """)

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

    initialize_inventory()

    from src.database.stock_movement_db import (
        initialize_stock_movement_table
    )

    initialize_stock_movement_table()


def save_order(order, customer_name="Walk-in Customer"):
    if not order.get("success"):
        raise ValueError("Cannot save an invalid order")

    if not order.get("items"):
        raise ValueError("Cannot save an order without items")

    from src.database.stock_movement_db import (
        record_stock_movement_with_cursor
    )

    connection = get_connection()

    try:
        cursor = connection.cursor()
        stock_movements = []

        # Deduct stock and track previous/new stock
        for item in order["items"]:
            quantity = int(item["quantity"])

            if quantity <= 0:
                raise ValueError(
                    f"Invalid quantity for {item['product']}"
                )

            cursor.execute("""
                SELECT stock
                FROM inventory
                WHERE LOWER(product_name) = LOWER(?)
            """, (item["product"],))

            stock_row = cursor.fetchone()

            if stock_row is None:
                raise ValueError(
                    f"Product not found: {item['product']}"
                )

            previous_stock = int(stock_row[0])

            cursor.execute("""
                UPDATE inventory
                SET stock = stock - ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE LOWER(product_name) = LOWER(?)
                AND stock >= ?
            """, (
                quantity,
                item["product"],
                quantity
            ))

            if cursor.rowcount == 0:
                raise ValueError(
                    f"Insufficient stock or product missing: "
                    f"{item['product']}"
                )

            new_stock = previous_stock - quantity

            stock_movements.append({
                "product_name": item["product"],
                "quantity": quantity,
                "previous_stock": previous_stock,
                "new_stock": new_stock
            })

        # Save order after stock deduction succeeds
        cursor.execute("""
            INSERT INTO orders (customer_name, total_amount)
            VALUES (?, ?)
        """, (
            customer_name,
            order["total_amount"]
        ))

        order_id = cursor.lastrowid

        # Save individual order items
        for item in order["items"]:
            cursor.execute("""
                INSERT INTO order_items
                (order_id, product_name, quantity, price, subtotal)
                VALUES (?, ?, ?, ?, ?)
            """, (
                order_id,
                item["product"],
                item["quantity"],
                item["price"],
                item["subtotal"]
            ))

        # Record sale movements in the same transaction
        for movement in stock_movements:
            record_stock_movement_with_cursor(
                cursor,
                product_name=movement["product_name"],
                movement_type="sale",
                quantity=movement["quantity"],
                previous_stock=movement["previous_stock"],
                new_stock=movement["new_stock"],
                reason="Order sale",
                reference_id=str(order_id)
            )

        connection.commit()
        return order_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_order_history():
    connection = get_connection()
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                o.order_id,
                o.customer_name,
                o.total_amount,
                o.status,
                o.created_at,
                i.product_name,
                i.quantity,
                i.price,
                i.subtotal
            FROM orders o
            LEFT JOIN order_items i
                ON o.order_id = i.order_id
            ORDER BY o.order_id DESC
        """)

        rows = cursor.fetchall()
        history = {}

        for row in rows:
            order_id = row["order_id"]

            if order_id not in history:
                history[order_id] = {
                    "order_id": order_id,
                    "customer": row["customer_name"],
                    "total": row["total_amount"],
                    "status": row["status"],
                    "created_at": row["created_at"],
                    "items": []
                }

            if row["product_name"]:
                history[order_id]["items"].append({
                    "product": row["product_name"],
                    "quantity": row["quantity"],
                    "price": row["price"],
                    "subtotal": row["subtotal"]
                })

        return list(history.values())

    finally:
        connection.close()


def update_order_status(order_id, status):
    """Update an existing order's status."""

    allowed_statuses = {
        "Pending",
        "Approved",
        "Rejected",
        "Cancelled"
    }

    if status not in allowed_statuses:
        raise ValueError("Invalid order status")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE orders
            SET status = ?
            WHERE order_id = ?
        """, (status, order_id))

        if cursor.rowcount == 0:
            raise ValueError(f"Order #{order_id} not found")

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def save_rejected_order(order, customer_name="Walk-in Customer"):
    """Save a rejected bill without deducting inventory stock."""

    if not order.get("success") or not order.get("items"):
        raise ValueError("Cannot save an invalid rejected order")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO orders (customer_name, total_amount, status)
            VALUES (?, ?, 'Rejected')
        """, (
            customer_name,
            order["total_amount"]
        ))

        order_id = cursor.lastrowid

        for item in order["items"]:
            cursor.execute("""
                INSERT INTO order_items
                (order_id, product_name, quantity, price, subtotal)
                VALUES (?, ?, ?, ?, ?)
            """, (
                order_id,
                item["product"],
                item["quantity"],
                item["price"],
                item["subtotal"]
            ))

        connection.commit()
        return order_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def cancel_order(order_id):
    """
    Cancel an approved order and restore its stock.
    Stock restoration, movement history and status update
    happen in one transaction.
    """

    from src.database.stock_movement_db import (
        record_stock_movement_with_cursor
    )

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT status
            FROM orders
            WHERE order_id = ?
        """, (order_id,))

        order = cursor.fetchone()

        if order is None:
            raise ValueError(f"Order #{order_id} not found")

        if order[0] != "Approved":
            raise ValueError(
                "Only approved orders can be cancelled. "
                f"Current status: {order[0]}"
            )

        cursor.execute("""
            SELECT product_name, quantity
            FROM order_items
            WHERE order_id = ?
        """, (order_id,))

        items = cursor.fetchall()

        if not items:
            raise ValueError("Order has no items")

        return_movements = []

        # Restore each product's stock
        for product_name, quantity in items:
            if quantity is None or int(quantity) <= 0:
                raise ValueError(
                    f"Invalid quantity for {product_name}"
                )

            cursor.execute("""
                SELECT stock
                FROM inventory
                WHERE LOWER(product_name) = LOWER(?)
            """, (product_name,))

            stock_row = cursor.fetchone()

            if stock_row is None:
                raise ValueError(
                    f"Inventory product not found: {product_name}"
                )

            previous_stock = int(stock_row[0])
            quantity = int(quantity)
            new_stock = previous_stock + quantity

            cursor.execute("""
                UPDATE inventory
                SET stock = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE LOWER(product_name) = LOWER(?)
            """, (
                new_stock,
                product_name
            ))

            if cursor.rowcount != 1:
                raise ValueError(
                    f"Inventory product not found: {product_name}"
                )

            return_movements.append({
                "product_name": product_name,
                "quantity": quantity,
                "previous_stock": previous_stock,
                "new_stock": new_stock
            })

        # Record returned stock movements
        for movement in return_movements:
            record_stock_movement_with_cursor(
                cursor,
                product_name=movement["product_name"],
                movement_type="return",
                quantity=movement["quantity"],
                previous_stock=movement["previous_stock"],
                new_stock=movement["new_stock"],
                reason="Cancelled order stock restoration",
                reference_id=str(order_id)
            )

        # Update order status
        cursor.execute("""
            UPDATE orders
            SET status = 'Cancelled'
            WHERE order_id = ?
            AND status = 'Approved'
        """, (order_id,))

        if cursor.rowcount != 1:
            raise ValueError("Order cancellation failed")

        connection.commit()

        return {
            "success": True,
            "order_id": order_id,
            "message": "Order cancelled and stock restored."
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()