import runpy
import shutil
import tempfile
from pathlib import Path
import importlib

root = Path.cwd()
live_db = root / "ordersathi.db"

if not live_db.exists():
    raise FileNotFoundError("ordersathi.db not found")

modules = [
    "src.database.db",
    "src.database.inventory_db",
    "src.database.purchase_db",
    "src.database.stock_movement_db",
    "src.database.example",
    "src.services.report_service",
]

with tempfile.TemporaryDirectory(prefix="ordersathi_test_") as temp:
    test_db = Path(temp) / "ordersathi_test.db"
    shutil.copy2(live_db, test_db)

    for name in modules:
        module = importlib.import_module(name)
        if hasattr(module, "DB_PATH"):
            module.DB_PATH = test_db

    tests = [
        "test_inventory.py",
        "test_save_order.py",
        "test_purchase_live.py",
    ]

    for test in tests:
        print(f"\n========== RUNNING {test} ==========")
        try:
            runpy.run_path(str(root / test), run_name="__main__")
            print(f"PASSED: {test}")
        except Exception as error:
            print(f"FAILED: {test}")
            print(f"ERROR: {error}")
            raise

    print("\nALL THREE ISOLATED TESTS COMPLETED!")

print("\nTemporary database deleted. Live database untouched.")
