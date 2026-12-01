
from src.services.supplier_service import compare_suppliers


def test_supplier_comparison():
    results = compare_suppliers("Khal", 20)

    assert isinstance(results, dict)
    assert results["success"] is True

    suppliers = results["suppliers"]

    assert len(suppliers) > 0

    costs = [item["total_cost"] for item in suppliers]
    assert costs == sorted(costs)

    print("\nKHAL SUPPLIER OPTIONS:")
    for item in suppliers:
        print(item)

    print("\nLOWEST COST SUPPLIER:")
    print(suppliers[0])


def test_minimum_order_filter():
    results = compare_suppliers("Khal", 1)

    assert results["success"] is False
    assert results["suppliers"] if "suppliers" in results else True

    print("\nMinimum order filter: PASSED")


def test_unknown_product():
    results = compare_suppliers("Unknown Test Product", 10)

    assert results["success"] is False
    assert "No supplier found" in results["message"]

    print("\nUnknown product handling: PASSED")


if __name__ == "__main__":
    test_supplier_comparison()
    test_minimum_order_filter()
    test_unknown_product()

    print("\nALL SUPPLIER COMPARISON TESTS PASSED!")
