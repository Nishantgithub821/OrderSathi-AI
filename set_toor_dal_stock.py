
import sqlite3
import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent
DB = BASE / "ordersathi.db"
CSV_FILE = BASE / "data" / "raw" / "shop_products.csv"

# Update CSV opening stock
with open(CSV_FILE, "r", encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(line for line in f if line.strip()))

found = False
for row in rows:
    if row["product_name"].strip().lower() == "toor dal":
        row["opening_stock"] = "100"
        found = True

if not found:
    raise Exception("Toor Dal not found in products CSV")

with open(CSV_FILE, "w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

# Update database
conn = sqlite3.connect(DB)
cur = conn.cursor()

try:
    cur.execute("BEGIN")

    # Main inventory table used by order validation
    cur.execute(
        "SELECT stock FROM inventory WHERE LOWER(TRIM(product_name)) = 'toor dal'"
    )
    result = cur.fetchone()
    previous_stock = int(result[0]) if result else 0

    if result:
        cur.execute("""
            UPDATE inventory
            SET stock = 100, updated_at = CURRENT_TIMESTAMP
            WHERE LOWER(TRIM(product_name)) = 'toor dal'
        """)
    else:
        cur.execute("""
            INSERT INTO inventory (product_name, stock, reorder_level, updated_at)
            VALUES ('Toor Dal', 100, 10, CURRENT_TIMESTAMP)
        """)

    # Shop inventory table
    cur.execute("""
        SELECT product_id FROM shop_inventory
        WHERE LOWER(TRIM(product_name)) = 'toor dal'
    """)
    shop_rows = cur.fetchall()

    if shop_rows:
        cur.execute("""
            UPDATE shop_inventory
            SET stock = 100
            WHERE LOWER(TRIM(product_name)) = 'toor dal'
        """)
    else:
        cur.execute("""
            INSERT INTO shop_inventory
            (product_id, category_id, product_name, selling_price,
             stock, aliases, unit)
            VALUES ('PRD009', 'CAT001', 'Toor Dal', 0,
                    100, 'arhar dal|toor', 'kg')
        """)

    # Record stock adjustment
    if previous_stock != 100:
        cur.execute("""
            INSERT INTO stock_movements
            (product_name, movement_type, quantity, previous_stock,
             new_stock, reason, reference_id, created_at)
            VALUES ('Toor Dal', 'ADJUSTMENT', ?, ?, 100,
                    'Opening stock set to 100 kg',
                    'MANUAL-TOOR-100', CURRENT_TIMESTAMP)
        """, (100 - previous_stock, previous_stock))

    conn.commit()
    print("SUCCESS: Toor Dal stock set to 100 kg (1 quintal).")

    cur.execute("""
        SELECT product_name, stock FROM inventory
        WHERE LOWER(TRIM(product_name)) = 'toor dal'
    """)
    print("Order inventory:", cur.fetchall())

    cur.execute("""
        SELECT product_name, stock FROM shop_inventory
        WHERE LOWER(TRIM(product_name)) = 'toor dal'
    """)
    print("Shop inventory:", cur.fetchall())

except Exception:
    conn.rollback()
    raise
finally:
    conn.close()
