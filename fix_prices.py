import sqlite3
import csv
from pathlib import Path

db = Path("ordersathi.db")
csv_file = Path("data/raw/shop_products.csv")

# Read correct prices from CSV
with open(csv_file, encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(line for line in f if line.strip())
    products = {
        row["product_name"].strip().lower(): float(row["selling_price"])
        for row in reader
        if row["selling_price"].strip()
    }

target_names = [
    "Toor Dal",
    "Buttermilk",
    "Curd",
    "Sweet Lassi",
    "Apple",
    "Banana",
    "Grapes",
]

conn = sqlite3.connect(db)
cursor = conn.cursor()

for name in target_names:
    price = products.get(name.lower())

    if price is None:
        print("CSV PRICE NOT FOUND:", name)
        continue

    cursor.execute("""
        UPDATE shop_inventory
        SET selling_price = ?
        WHERE LOWER(TRIM(product_name)) = LOWER(?)
    """, (price, name))

    print(name, "| CSV price:", price, "| DB rows updated:", cursor.rowcount)

conn.commit()
conn.close()

print("\nPrice update completed.")