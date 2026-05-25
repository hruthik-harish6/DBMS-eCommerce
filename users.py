"""
=======================================================
  USERS.PY — User Registration & Login (Pure sqlite3)
=======================================================

DBMS CONCEPTS COVERED:
  - INSERT INTO  → Add new user (Registration)
  - SELECT WHERE → Find user by username/email (Login)
  - UNIQUE constraint handling (duplicate user check)
  - Password hashing with werkzeug

Teacher Explanation:
  - register_user()  inserts a new row into the users table
  - login_user()     selects a row and verifies the password
  - We use parameterized queries (?) to prevent SQL Injection
  - Never store plain-text passwords — always hash them
=======================================================
"""

from database import get_db_connection
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3


# ──────────────────────────────────────────────────────
# REGISTRATION — INSERT INTO users
# ──────────────────────────────────────────────────────

def register_user(username, email, password, address=""):
    """
    DBMS OPERATION: INSERT INTO users

    SQL Executed:
        INSERT INTO users (username, email, password, address)
        VALUES (?, ?, ?, ?)

    Parameters passed as tuple (?, ?, ?, ?) — prevents SQL Injection.

    Returns:
        (True, "Success message")   if registration works
        (False, "Error message")    if username/email already exists
    """
    # Hash the password before storing — NEVER store plain text
    hashed_password = generate_password_hash(password)

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # ── DBMS: INSERT Statement ──
        cursor.execute("""
            INSERT INTO users (username, email, password, address)
            VALUES (?, ?, ?, ?)
        """, (username, email, hashed_password, address))
        # The (?, ?, ?, ?) are placeholders — values are passed separately
        # This is called a "Parameterized Query" or "Prepared Statement"

        conn.commit()  # Save changes to database permanently
        return True, "Registration successful!"

    except sqlite3.IntegrityError as e:
        # UNIQUE constraint on username/email was violated
        # sqlite3.IntegrityError is raised when UNIQUE or NOT NULL fails
        if "username" in str(e):
            return False, "Username already taken."
        elif "email" in str(e):
            return False, "Email already registered."
        return False, f"Registration failed: {str(e)}"

    finally:
        conn.close()  # Always close connection


# ──────────────────────────────────────────────────────
# LOGIN — SELECT FROM users WHERE username = ?
# ──────────────────────────────────────────────────────

def login_user(username, password):
    """
    DBMS OPERATION: SELECT with WHERE clause

    SQL Executed:
        SELECT * FROM users WHERE username = ?

    Steps:
      1. Find user row by username (SELECT)
      2. If found, verify password hash
      3. Return user data if match, else error

    Returns:
        (True, user_row)        if login successful
        (False, "error msg")    if not found or wrong password
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    # ── DBMS: SELECT with WHERE ──
    cursor.execute("""
        SELECT user_id, username, email, address, created_at
        FROM users
        WHERE username = ?
    """, (username,))
    # Note: (username,) — must be a tuple, even for one value

    user = cursor.fetchone()  # fetchone() returns ONE row or None
    conn.close()

    if user is None:
        # No row found — username doesn't exist
        return False, "Username not found."

    # ── Password Verification ──
    # check_password_hash compares plain password with stored hash
    if not check_password_hash(user["password"] if "password" in user.keys() else "", password):
        # Re-query with password included for verification
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        user_with_pass = cursor.fetchone()
        conn.close()

        if not check_password_hash(user_with_pass["password"], password):
            return False, "Incorrect password."
        return True, dict(user_with_pass)

    return True, dict(user)


def get_user_by_id(user_id):
    """
    DBMS OPERATION: SELECT WHERE user_id = ?

    Used to load profile page or session info.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT user_id, username, email, address, created_at
        FROM users
        WHERE user_id = ?
    """, (user_id,))

    user = cursor.fetchone()
    conn.close()
    return dict(user) if user else None


def update_user_address(user_id, new_address):
    """
    DBMS OPERATION: UPDATE users SET address = ? WHERE user_id = ?

    SQL Executed:
        UPDATE users
        SET address = ?
        WHERE user_id = ?
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE users
        SET address = ?
        WHERE user_id = ?
    """, (new_address, user_id))

    conn.commit()
    conn.close()
    return True


def get_all_users():
    """
    DBMS OPERATION: SELECT ALL rows from users
    Used by admin panel to see all registered users.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT user_id, username, email, address, created_at
        FROM users
        ORDER BY created_at DESC
    """)

    users = cursor.fetchall()  # fetchall() returns ALL matching rows as list
    conn.close()
    return [dict(u) for u in users]
