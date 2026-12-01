
from src.services.order_parser import parse_order_message
from src.services.order_service import create_order


def main():
    message = "2 boxes parle g, 1 packet tata salt"

    parsed = parse_order_message(message)

    print("\n--- ORDER PARSER RESULT ---")
    print(parsed)

    if not parsed.get("success"):
        print("\nParser failed.")
        return

    order_items = parsed.get("items", [])

    if not order_items:
        print("\nNo order items were detected.")
        return

    order = create_order(order_items)

    print("\n--- ORDER PREVIEW ---")
    print(order)

    if order.get("success"):
        print("\nOrder preview successful.")
        print("Total amount:", order["total_amount"])
    else:
        print("\nOrder preview has errors:")
        for error in order.get("errors", []):
            print("-", error)


if __name__ == "__main__":
    main()
