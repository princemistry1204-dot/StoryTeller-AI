import bcrypt
from database import get_db_connection
from schemas import User, UserCreate

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def check_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def register_user(user_data: UserCreate):
    hashed = hash_password(user_data.password)
    try:
        with get_db_connection() as conn:
            cursor = conn.execute(
                "INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, 'user')",
                (user_data.name, user_data.email, hashed)
            )
            conn.commit()
            return True, "Registration successful!"
    except Exception as e:
        return False, str(e)

def login_user(email, password):
    with get_db_connection() as conn:
        user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if user and check_password(password, user['password_hash']):
            return User(
                id=user['id'],
                name=user['name'],
                email=user['email'],
                role=user['role'],
                language=user['language']
            )
    return None
