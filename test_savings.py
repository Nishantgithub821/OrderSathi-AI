
from src.services.supplier_service import compare_suppliers

products = [
    {"name": "Cattle Feed", "quantity": 20},
    {"name": "Khal", "quantity": 15}
]

print("\n========== ORDERSATHI AI ==========")
print("       PURCHASE SAVINGS REPORT")
print("==================================")

total_savings = 0

for item in products:
    result = compare_suppliers(
        item["name"],
        item["quantity"]
    )

    if not result["success"]:
        print(f"\n{item['name']}: {result['message']}")
        continue

    suppliers = result["suppliers"]
    best = suppliers[0]
    worst = suppliers[-1]

    savings = worst["total_cost"] - best["total_cost"]
    total_savings += savings

    print(f"\nProduct: {item['name']}")
    print(f"Quantity: {item['quantity']} bags")
    print(f"Best Supplier: {best['supplier_name']}")
    print(f"Best Total: Rs. {best['total_cost']:.2f}")
    print(f"Most Expensive: {worst['supplier_name']}")
    print(f"Potential Savings: Rs. {savings:.2f}")

print("\n==================================")
print(f"TOTAL POTENTIAL SAVINGS: Rs. {total_savings:.2f}")
print("==================================")
