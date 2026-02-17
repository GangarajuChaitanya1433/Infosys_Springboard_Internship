import sqlite3

DB_NAME = "books.db"

def get_connection():
    return sqlite3.connect(DB_NAME)

def create_tables():
    conn = get_connection()
    cur = conn.cursor()

    # USERS TABLE
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        role TEXT
    )
    """)

    # ADD NEW COLUMNS (SAFE)
    try:
        cur.execute("ALTER TABLE users ADD COLUMN email TEXT")
    except:
        pass

    try:
        cur.execute("ALTER TABLE users ADD COLUMN gender TEXT")
    except:
        pass

    try:
        cur.execute("ALTER TABLE users ADD COLUMN country TEXT")
    except:
        pass

    # BOOKS TABLE
    cur.execute("""
    CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        author TEXT,
        content TEXT,
        uploaded_by TEXT,
        uploaded_at TEXT
    )
    """)

    # SUMMARIES TABLE
    cur.execute("""
    CREATE TABLE IF NOT EXISTS summaries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        book_id INTEGER,
        summary TEXT,
        generated_at TEXT,
        FOREIGN KEY(book_id) REFERENCES books(id)
    )
    """)

    conn.commit()
    conn.close()
