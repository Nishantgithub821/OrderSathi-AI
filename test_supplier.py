
from src.services.supplier_service import compare_suppliers

result = compare_suppliers("Cattle Feed", 20)

print("\n========== SUPPLIER COMPARISON ==========")

if result["success"]:
    print("Product:", result["product"])
    print("Quantity:", result["quantity"], "bags")

    for supplier in result["suppliers"]:
        print(
            f"\n{supplier['supplier_name']}"
            f"\nPrice per bag: Rs. {supplier['price_per_bag']}"
            f"\nTotal cost: Rs. {supplier['total_cost']}"
            f"\nDelivery: {supplier['delivery_days']} days"
        )

    best = result["suppliers"][0]
    print("\nBEST PRICE:", best["supplier_name"])
else:
    print(result["message"])
