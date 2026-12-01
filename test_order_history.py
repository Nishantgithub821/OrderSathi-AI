from src.database.db import get_order_history

orders = get_order_history()

print("\n" + "=" * 50)
print("              ORDERSATHI AI")
print("                ORDER HISTORY")
print("=" * 50)

if not orders:
    print("No orders found.")

for order in orders:
    print(f"\nOrder ID : {order['order_id']}")
    print(f"Customer : {order['customer']}")
    print(f"Date     : {order['created_at']}")
    print(f"Status   : {order['status']}")
    print("-" * 50)

    for item in order["items"]:
        print(
            f"{item['product']:<25} "
            f"x {item['quantity']:<3} "
            f"Rs. {item['subtotal']:.2f}"
        )

    print("-" * 50)
    print(f"TOTAL: Rs. {order['total']:.2f}")
    print("=" * 50)