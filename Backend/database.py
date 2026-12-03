import sqlite3
import os

def get_db_connection():
    conn = sqlite3.connect("storyteller.db")
    conn.row_factory = sqlite3.Row
    return conn

conn = get_db_connection()

def init_db():
    # Use a local connection for init to ensure row_factory is set if needed
    # although for CREATE TABLE it doesn't matter.
    with get_db_connection() as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK (role IN ('user', 'admin')),
            language TEXT DEFAULT 'English'
        )''')
        # Chats table
        conn.execute('''CREATE TABLE IF NOT EXISTS chats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            story TEXT NOT NULL,
            moral TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )''')
        # Messages table (for follow-up Q&A)
        conn.execute('''CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id INTEGER NOT NULL,
            role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (chat_id) REFERENCES chats (id)
        )''')
        # Add columns for newer schema fields if they don't exist yet
        existing_cols = {row[1] for row in conn.execute("PRAGMA table_info(chats)").fetchall()}
        if "summary" not in existing_cols:
            conn.execute("ALTER TABLE chats ADD COLUMN summary TEXT DEFAULT ''")
        if "key_points" not in existing_cols:
            conn.execute("ALTER TABLE chats ADD COLUMN key_points TEXT DEFAULT '[]'")
        if "questions" not in existing_cols:
            conn.execute("ALTER TABLE chats ADD COLUMN questions TEXT DEFAULT '[]'")
        if "images" not in existing_cols:
            conn.execute("ALTER TABLE chats ADD COLUMN images TEXT DEFAULT '[]'")
        conn.commit()
