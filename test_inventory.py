
from src.database.inventory_db import (
    initialize_inventory,
    get_inventory,
    add_stock,
    reduce_stock
)

initialize_inventory()

print("\n========== INVENTORY REPORT ==========")

for item in get_inventory():
    print(
        f"{item['product_name']:<22}"
        f"Stock: {item['stock']}"
    )

print("\nTesting stock update...")

add_stock("Parle-G Biscuit", 10)
reduce_stock("Parle-G Biscuit", 2)

print("\nUpdated Inventory:")

for item in get_inventory():
    print(f"{item['product_name']}: {item['stock']}")

print("\nInventory test completed successfully!")
