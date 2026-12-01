
from src.services.order_parser import parse_order_message

message = "2 bags cattle feed, 1 bag khal"

result = parse_order_message(message)

print("\n========== AI ORDER UNDERSTANDING ==========")
print("Customer Message:", message)

print("\nParsed Items:")

for item in result["items"]:
    print(
        f"{item['product_name']} "
        f"-> Quantity: {item['quantity']}"
    )

print("\nErrors:", result["errors"])
print("\nSuccess:", result["success"])

# Test unknown product
print("\n========== UNKNOWN PRODUCT TEST ==========")

unknown_result = parse_order_message(
    "5 bags unknown product"
)

print(unknown_result)
