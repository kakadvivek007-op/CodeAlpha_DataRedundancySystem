import sqlite3
import hashlib

# ---------------- Database Setup ---------------- #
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

# ---------------- Utility Functions ---------------- #
def normalize_data(data):
    """Normalize data to avoid false positives"""
    return data.strip().lower()

def generate_hash(data):
    """Generate SHA-256 hash"""
    return hashlib.sha256(data.encode()).hexdigest()

def is_duplicate(data_hash):
    """Check if data already exists"""
    cursor.execute("SELECT * FROM data_store WHERE data_hash = ?", (data_hash,))
    return cursor.fetchone() is not None

# ---------------- Core Logic ---------------- #
def add_data(new_data):
    normalized_data = normalize_data(new_data)
    data_hash = generate_hash(normalized_data)

    if is_duplicate(data_hash):
        print("❌ Redundant Data Detected. Not Stored.")
    else:
        cursor.execute(
            "INSERT INTO data_store (data, data_hash) VALUES (?, ?)",
            (normalized_data, data_hash)
        )
        conn.commit()
        print("✅ Unique Data Stored Successfully.")

# ---------------- Test ---------------- #
if __name__ == "__main__":
    while True:
        user_input = input("\nEnter data (or type exit): ")
        if user_input.lower() == "exit":
            break
        add_data(user_input)

conn.close()
