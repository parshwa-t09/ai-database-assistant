
import sqlite3

connection = sqlite3.connect("data/chat_history.db")

tables = connection.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
""").fetchall()

for (table_name,) in tables:
    print(f"\nTABLE: {table_name}")

    columns = connection.execute(
        f"PRAGMA table_info({table_name})"
    ).fetchall()

    for column in columns:
        print(column)

connection.close()
