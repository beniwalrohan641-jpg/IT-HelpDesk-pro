
import sqlite3

def connect_db():
    conn = sqlite3.connect("tickets.db")
    return conn

def create_table():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            issue TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Open'
        )
    """)

    cursor.execute("PRAGMA table_info(tickets)")
    columns = [column[1] for column in cursor.fetchall()]

    if "status" not in columns:
        cursor.execute("""
            ALTER TABLE tickets
            ADD COLUMN status TEXT NOT NULL DEFAULT 'Open'
        """)

    conn.commit()
    conn.close()

create_table()

print("Database created successfully!")