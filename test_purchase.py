
from src.database.purchase_db import (
    initialize_purchase_table,
    save_purchase,
    get_purchase_history
)

initialize_purchase_table()

purchase_id = save_purchase(
    supplier="Gupta Wholesale",
    product="Cattle Feed",
    quantity=20,
    price=1200
)

print("\nPURCHASE SAVED SUCCESSFULLY")
print("Purchase ID:", purchase_id)

print("\n========== PURCHASE HISTORY ==========")

for purchase in get_purchase_history():
    print(
        f"\nSupplier: {purchase['supplier_name']}"
        f"\nProduct: {purchase['product_name']}"
        f"\nQuantity: {purchase['quantity']} bags"
        f"\nTotal: Rs. {purchase['total_amount']}"
        f"\nDate: {purchase['purchase_date']}"
    )
