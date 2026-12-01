from src.database.purchase_db import save_purchase, get_purchase_history
from src.database.inventory_db import get_inventory

print("\n--- BEFORE PURCHASE ---")
for item in get_inventory():
    if item["product_name"].lower() == "khal":
        print(item)

print("\n--- SAVING TEST PURCHASE ---")

try:
    purchase_id = save_purchase(
        supplier="Agro Suppliers",
        product="Khal",
        quantity=5,
        price=920
    )
    print("Purchase saved successfully. ID:", purchase_id)

except Exception as error:
    print("PURCHASE FAILED:", error)

print("\n--- AFTER PURCHASE ---")
for item in get_inventory():
    if item["product_name"].lower() == "khal":
        print(item)

print("\n--- RECENT PURCHASE HISTORY ---")
for purchase in get_purchase_history()[:5]:
    print(purchase)