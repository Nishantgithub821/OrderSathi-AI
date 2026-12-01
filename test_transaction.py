
from src.database.db import (
    initialize_database,
    save_order,
    get_order_history
)

from src.database.inventory_db import get_inventory

initialize_database()

product_name = "Parle-G Biscuit"

# Get stock before test
inventory_before = get_inventory()

product_before = next(
    (item for item in inventory_before
     if item["product_name"] == product_name),
    None
)

if product_before is None:
    raise Exception("Test product not found in inventory")

stock_before = product_before["stock"]
orders_before = len(get_order_history())

print("\n========== TRANSACTION SAFETY TEST ==========")
print("Stock before:", stock_before)
print("Orders before:", orders_before)

# Intentionally request more stock than available
test_order = {
    "success": True,
    "items": [{
        "product": product_name,
        "quantity": 999999,
        "price": 120,
        "subtotal": 119999880
    }],
    "total_amount": 119999880
}

try:
    save_order(test_order, "Transaction Test")
    raise Exception("TEST FAILED: Invalid order was saved")

except ValueError as error:
    print("\nExpected error:", error)

# Verify stock and order history remain unchanged
inventory_after = get_inventory()

product_after = next(
    item for item in inventory_after
    if item["product_name"] == product_name
)

orders_after = len(get_order_history())

print("\nStock after:", product_after["stock"])
print("Orders after:", orders_after)

if (
    product_after["stock"] == stock_before
    and orders_after == orders_before
):
    print("\nSUCCESS: Transaction rollback is working!")
else:
    raise Exception("TEST FAILED: Database changed unexpectedly")
