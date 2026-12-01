
from src.database.db import initialize_database
from src.database.purchase_db import initialize_purchase_table
from src.services.report_service import (
    get_business_summary,
    get_recent_sales,
    get_recent_purchases
)

initialize_database()
initialize_purchase_table()

print("\n========== BUSINESS SUMMARY ==========")

summary = get_business_summary()

for key, value in summary.items():
    print(f"{key}: {value}")

print("\n========== RECENT SALES ==========")

for sale in get_recent_sales():
    print(sale)

print("\n========== RECENT PURCHASES ==========")

for purchase in get_recent_purchases():
    print(purchase)

print("\nReports test completed!")
