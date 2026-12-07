from db import get_connection

def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS petitions (
        id TEXT PRIMARY KEY,
        url TEXT UNIQUE,
        title TEXT,
        description TEXT,
        creator TEXT,
        target_signatures INTEGER,
        category TEXT,
        sentiment TEXT,
        lat REAL,
        lon REAL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS petition_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        petition_id TEXT,
        signatures INTEGER,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(petition_id) REFERENCES petitions(id)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password_hash TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()
    print("Database initialized with robust schema")

if __name__ == "__main__":
    init_db()