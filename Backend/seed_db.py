import bcrypt
from database import get_db_connection

def add_user(name, email, password, role='user'):
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    with get_db_connection() as conn:
        try:
            conn.execute(
                "INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, ?)",
                (name, email, hashed, role)
            )
            conn.commit()
            print(f"User {email} added successfully")
        except Exception as e:
            print(f"Error adding user {email}: {e}")

if __name__ == "__main__":
    add_user("Admin User", "admin@storyteller.ai", "admin123", "admin")
    add_user("Test User", "user@storyteller.ai", "user123", "user")
