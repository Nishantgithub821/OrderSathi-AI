from src.services.order_service import create_order

order = create_order([
    {"product_name": "parle g", "quantity": 2},
    {"product_name": "namak", "quantity": 3}
])

print("\n" + "=" * 48)
print("             ORDERSATHI AI")
print("          SMART ORDER RECEIPT")
print("=" * 48)

if order["success"]:
    print(f"\n{'PRODUCT':<22}{'QTY':>5}{'PRICE':>9}{'TOTAL':>10}")
    print("-" * 48)

    for item in order["items"]:
        print(
            f"{item['product']:<22}"
            f"{item['quantity']:>5}"
            f"{item['price']:>9.2f}"
            f"{item['subtotal']:>10.2f}"
        )

    print("-" * 48)
    print(f"{'GRAND TOTAL':>36} Rs. {order['total_amount']:.2f}")
    print("=" * 48)
    print("          ORDER CREATED SUCCESSFULLY")
    print("=" * 48)

else:
    print("\nORDER COULD NOT BE COMPLETED")
    for error in order["errors"]:
        print("->", error)

print()