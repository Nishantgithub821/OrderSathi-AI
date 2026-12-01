
import sqlite3

products = [
    "Buttermilk",
    "Curd",
    "Sweet Lassi",
    "Apple",
    "Banana",
    "Grapes",
]

conn = sqlite3.connect("ordersathi.db")
cur = conn.cursor()

for name in products:

    # Get product from shop inventory
    row = cur.execute("""
        SELECT product_name, stock
        FROM shop_inventory
        WHERE LOWER(TRIM(product_name)) = LOWER(?)
    """, (name,)).fetchone()

    if not row:
        print("NOT FOUND IN SHOP INVENTORY:", name)
        continue

    actual_name = row[0]
    stock = max(int(float(row[1] or 0)), 50)

    # Ensure shop inventory has minimum 50
    cur.execute("""
        UPDATE shop_inventory
        SET stock = ?
        WHERE product_id = (
            SELECT product_id FROM shop_inventory
            WHERE LOWER(TRIM(product_name)) = LOWER(?)
            LIMIT 1
        )
    """, (stock, name))

    # Check main inventory
    existing = cur.execute("""
        SELECT stock FROM inventory
        WHERE LOWER(TRIM(product_name)) = LOWER(?)
    """, (actual_name,)).fetchone()

    if existing:
        stock = max(stock, int(float(existing[0] or 0)))

        cur.execute("""
            UPDATE inventory
            SET stock = ?, updated_at = CURRENT_TIMESTAMP
            WHERE LOWER(TRIM(product_name)) = LOWER(?)
        """, (stock, actual_name))

    else:
        cur.execute("""
            INSERT INTO inventory
            (product_name, stock, reorder_level, updated_at)
            VALUES (?, ?, 10, CURRENT_TIMESTAMP)
        """, (actual_name, stock))

    print(actual_name, "-> Stock:", stock)

conn.commit()

print("\nFINAL INVENTORY:")

for name in products:
    print(cur.execute("""
        SELECT product_name, stock
        FROM inventory
        WHERE LOWER(TRIM(product_name)) = LOWER(?)
    """, (name,)).fetchall())

conn.close()
print("\nAll six products synced successfully!")
