"""
Authentication module for user registration and login.
Handles user credentials and session management.
"""

import sqlite3
import hashlib
import json
from pathlib import Path
from datetime import datetime


class AuthManager:
    """Manage user authentication with SQLite database."""
    
    def __init__(self, db_path: str = "data/users.db"):
        """Initialize the authentication manager."""
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """Create users table if it doesn't exist."""
        Path("data").mkdir(exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP
            )
        """)
        conn.commit()
        conn.close()
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a password using SHA-256."""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def register_user(self, username: str, email: str, password: str) -> tuple[bool, str]:
        """
        Register a new user.
        Returns (success, message)
        """
        # Validate input
        if not username or len(username) < 3:
            return False, "Username must be at least 3 characters long."
        if not email or "@" not in email:
            return False, "Invalid email address."
        if not password or len(password) < 6:
            return False, "Password must be at least 6 characters long."
        
        # Hash password
        password_hash = self.hash_password(password)
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                (username, email, password_hash)
            )
            conn.commit()
            conn.close()
            return True, f"User '{username}' registered successfully!"
        except sqlite3.IntegrityError as e:
            if "username" in str(e):
                return False, f"Username '{username}' already exists."
            elif "email" in str(e):
                return False, f"Email '{email}' already registered."
            else:
                return False, f"Registration failed: {str(e)}"
        except Exception as e:
            return False, f"Registration error: {str(e)}"
    
    def login_user(self, username: str, password: str) -> tuple[bool, str]:
        """
        Authenticate a user.
        Returns (success, message)
        """
        if not username or not password:
            return False, "Username and password are required."
        
        password_hash = self.hash_password(password)
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, username FROM users WHERE username = ? AND password_hash = ?",
                (username, password_hash)
            )
            user = cursor.fetchone()
            
            if user:
                # Update last login time
                cursor.execute(
                    "UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?",
                    (user[0],)
                )
                conn.commit()
                conn.close()
                return True, f"Welcome back, {user[1]}!"
            else:
                conn.close()
                return False, "Invalid username or password."
        except Exception as e:
            return False, f"Login error: {str(e)}"
    
    def user_exists(self, username: str) -> bool:
        """Check if a user exists."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
            result = cursor.fetchone()
            conn.close()
            return result is not None
        except Exception:
            return False
    
    def get_user_id(self, username: str) -> int | None:
        """Get user ID by username."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
            result = cursor.fetchone()
            conn.close()
            return result[0] if result else None
        except Exception:
            return None
