import sqlite3
import hashlib

# ---------------- Utility Functions ---------------- #
def normalize_data(data):
    return data.strip().lower()

def generate_hash(data):
    return hashlib.sha256(data.encode("utf-8")).hexdigest()

def is_duplicate(cursor, data_hash):
    cursor.execute(
        "SELECT 1 FROM data_store WHERE data_hash = ?",
        (data_hash,)
    )
    return cursor.fetchone() is not None

def add_data(cursor, conn, new_data):
    normalized_data = normalize_data(new_data)
    data_hash = generate_hash(normalized_data)

    try:
        if is_duplicate(cursor, data_hash):
            print("❌ Redundant Data Detected. Not Stored.")
            return

        cursor.execute(
            "INSERT INTO data_store (data, data_hash) VALUES (?, ?)",
            (normalized_data, data_hash)
        )
        conn.commit()
        print("✅ Unique Data Stored Successfully.")

    except sqlite3.IntegrityError:
        conn.rollback()
        print("❌ Duplicate entry blocked by database.")

# ---------------- Main ---------------- #
if __name__ == "__main__":
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS data_store (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        data TEXT UNIQUE,
        data_hash TEXT UNIQUE
    )
    """)
    conn.commit()

    try:
        while True:
            user_input = input("\nEnter data (or type exit): ")
            if user_input.lower() == "exit":
                break
            add_data(cursor, conn, user_input)
    finally:
        conn.close()
