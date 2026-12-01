from src.database.db import initialize_database, DB_PATH

initialize_database()

print("\n" + "=" * 40)
print("       ORDERSATHI AI DATABASE")
print("=" * 40)
print("Database Status : CONNECTED")
print("Database File   :", DB_PATH.name)
print("Initialization  : SUCCESS")
print("=" * 40)