from src.services.order_service import create_order
from src.database.db import initialize_database, save_order

# Create database tables
initialize_database()

# Create sample order
order = create_order([
    {"product_name": "parle g", "quantity": 2},
    {"product_name": "namak", "quantity": 3}
])

# Save order in database
if order["success"]:
    order_id = save_order(order, "Ram General Store")

    print("\n" + "=" * 40)
    print("       ORDERSATHI AI")
    print("=" * 40)
    print("Customer :", "Ram General Store")
    print("Order ID :", order_id)
    print("Total    : Rs.", order["total_amount"])
    print("Status   : SAVED SUCCESSFULLY")
    print("=" * 40)
else:
    print("Order Errors:", order["errors"])