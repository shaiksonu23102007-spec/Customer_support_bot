
import sqlite3
from pathlib import Path
from passlib.context import CryptContext
from jose import jwt
from datetime import datetime, timedelta, timezone

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "users.db"

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

SECRET_KEY = "change-this-to-a-long-random-secret-before-deployment"
ALGORITHM = "HS256"


# Database connection
def get_connection():
    connection = sqlite3.connect(
        DB_PATH,
        timeout=30
    )
    connection.execute("PRAGMA busy_timeout = 30000")
    return connection


# Create user table
def create_user_table():
    connection = get_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        """)
        connection.commit()
    finally:
        connection.close()


# Register user
def register_user(username, email, password):
    create_user_table()

    hashed_password = pwd_context.hash(password)

    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        connection.execute(
            """
            INSERT INTO users (username, email, password)
            VALUES (?, ?, ?)
            """,
            (username, email, hashed_password)
        )

        connection.commit()

        return True, "Account created successfully!"

    except sqlite3.IntegrityError:
        connection.rollback()
        return False, "Username or email already exists."

    except sqlite3.OperationalError:
        connection.rollback()
        return False, "Database is busy. Please try again."

    finally:
        connection.close()


# Verify user
def verify_user(email, password):
    create_user_table()

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT id, username, password FROM users WHERE email = ?",
            (email,)
        )

        user = cursor.fetchone()

    finally:
        connection.close()

    if user and pwd_context.verify(password, user[2]):
        return {
            "id": user[0],
            "username": user[1]
        }

    return None


# Create access token
def create_access_token(user_id):
    payload = {
        "sub": str(user_id),
        "exp": datetime.now(timezone.utc) + timedelta(hours=2)
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


# Initialize database
create_user_table()
