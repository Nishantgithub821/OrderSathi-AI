import sqlite3

conn = sqlite3.connect("ordersathi.db")
tables = conn.execute("""
    SELECT name FROM sqlite_master
    WHERE type='table'
""").fetchall()

for (table,) in tables:
    columns = conn.execute(
        f'PRAGMA table_info("{table}")'
    ).fetchall()

    print("\nTABLE:", table)
    print("COLUMNS:", [col[1] for col in columns])

conn.close()