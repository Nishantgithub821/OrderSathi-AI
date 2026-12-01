import runpy
import shutil
import tempfile
import sqlite3
import importlib
from pathlib import Path

ROOT = Path.cwd()
LIVE_DB = ROOT / "ordersathi.db"

if not LIVE_DB.exists():
    raise FileNotFoundError("ordersathi.db not found")

MODULES = [
    "src.database.db",
    "src.database.inventory_db",
    "src.database.purchase_db",
    "src.database.stock_movement_db",
    "src.database.example",
    "src.services.report_service",
]

def get_stock(conn, product):
    row = conn.execute(
        "SELECT stock FROM inventory WHERE LOWER(product_name)=LOWER(?)",
        (product,)
    ).fetchone()
    if row is None:
        raise AssertionError(f"Product not found: {product}")
    return row[0]

def get_count(conn, table):
    return conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]

print("\n========== ORDERSATHI AI E2E TEST ==========")

with tempfile.TemporaryDirectory(prefix="ordersathi_e2e_") as temp:
    TEST_DB = Path(temp) / "ordersathi_e2e.db"
    shutil.copy2(LIVE_DB, TEST_DB)

    for name in MODULES:
        module = importlib.import_module(name)
        if hasattr(module, "DB_PATH"):
            module.DB_PATH = TEST_DB

    conn = sqlite3.connect(TEST_DB)

    # BASELINE
    parle_before = get_stock(conn, "Parle-G Biscuit")
    khal_before = get_stock(conn, "Khal")
    orders_before = get_count(conn, "orders")
    purchases_before = get_count(conn, "purchases")

    conn.close()

    print("\nBASELINE:")
    print("Parle-G:", parle_before)
    print("Khal:", khal_before)
    print("Orders:", orders_before)
    print("Purchases:", purchases_before)

    # STEP 1: INVENTORY TEST
    print("\n========== STEP 1: INVENTORY ==========")
    runpy.run_path(str(ROOT / "test_inventory.py"), run_name="__main__")
    print("INVENTORY STEP PASSED")

    # STEP 2: CUSTOMER ORDER
    print("\n========== STEP 2: CUSTOMER ORDER ==========")
    runpy.run_path(str(ROOT / "test_save_order.py"), run_name="__main__")
    print("ORDER SAVE STEP PASSED")

    # STEP 3: PURCHASE
    print("\n========== STEP 3: PURCHASE ==========")
    runpy.run_path(str(ROOT / "test_purchase_live.py"), run_name="__main__")
    print("PURCHASE STEP PASSED")

    # STEP 4: VERIFY FINAL DATABASE
    print("\n========== STEP 4: FINAL VERIFICATION ==========")

    conn = sqlite3.connect(TEST_DB)

    parle_after = get_stock(conn, "Parle-G Biscuit")
    khal_after = get_stock(conn, "Khal")
    orders_after = get_count(conn, "orders")
    purchases_after = get_count(conn, "purchases")

    conn.close()

    print("Parle-G stock change:", parle_after - parle_before)
    print("Khal stock change:", khal_after - khal_before)
    print("New orders:", orders_after - orders_before)
    print("New purchases:", purchases_after - purchases_before)

    assert parle_after - parle_before == 6, "Parle-G stock verification failed"
    assert khal_after - khal_before == 5, "Khal stock verification failed"
    assert orders_after - orders_before == 1, "Order count verification failed"
    assert purchases_after - purchases_before == 1, "Purchase count verification failed"

    print("\nALL E2E ASSERTIONS PASSED!")

print("\nTemporary database cleaned up.")
print("Original ordersathi.db was not modified.")
print("\n========== E2E TEST SUCCESSFUL ==========")
