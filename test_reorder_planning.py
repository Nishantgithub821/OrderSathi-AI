
from src.services.reorder_planning_service import (
    get_supplier_aware_reorder_plan
)


def test_minimum_order_adjustment():
    result = get_supplier_aware_reorder_plan("Khal", 1)

    assert result["success"] is True
    assert result["recommended_quantity"] >= 1
    assert result["adjusted_for_minimum_order"] is True

    print("Minimum order adjustment: PASSED")


def test_normal_quantity():
    result = get_supplier_aware_reorder_plan("Khal", 20)

    assert result["success"] is True
    assert result["recommended_quantity"] == 20
    assert result["adjusted_for_minimum_order"] is False

    print("Normal reorder plan: PASSED")


def test_invalid_quantity():
    try:
        get_supplier_aware_reorder_plan("Khal", -5)
    except ValueError:
        print("Invalid quantity validation: PASSED")
    else:
        raise AssertionError("Negative quantity was accepted")


if __name__ == "__main__":
    test_minimum_order_adjustment()
    test_normal_quantity()
    test_invalid_quantity()

    print("\nALL REORDER PLANNING TESTS PASSED!")
