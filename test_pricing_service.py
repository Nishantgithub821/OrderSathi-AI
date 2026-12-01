from src.services.pricing_service import (
    load_product_prices,
    update_selling_price
)

print("CURRENT PRODUCT PRICES")
print(load_product_prices().to_string(index=False))

print("\nTEST INVALID PRICE")
print(update_selling_price("Khal", 0))
