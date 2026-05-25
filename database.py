"""
=======================================================
  DATABASE.PY — Pure sqlite3 DBMS Connection Module
=======================================================

DBMS CONCEPT: This file handles:
  1. Database Connection     — sqlite3.connect()
  2. DDL (Data Definition)   — CREATE TABLE statements
  3. Referential Integrity   — FOREIGN KEY constraints
  4. Schema Initialization   — called once at startup

Teacher Explanation:
  - We use sqlite3 module (built into Python, no install needed)
  - get_db_connection() returns a connection object to talk to the DB
  - Row factory lets us access columns by name: row["column_name"]
  - FOREIGN KEY pragma must be ON every connection (SQLite quirk)
  - init_db() creates all 4 tables if they don't already exist
=======================================================
"""

import sqlite3  # Python's built-in DBMS interface for SQLite

DATABASE = "ecommerce.db"  # The physical file where all data is stored


def get_db_connection():
    """
    DBMS CONCEPT: Opens a connection to the SQLite database file.

    - sqlite3.connect(DATABASE)  → opens/creates the .db file
    - row_factory = sqlite3.Row  → lets us use row["column_name"] syntax
    - PRAGMA foreign_keys = ON   → enforces FOREIGN KEY constraints
                                   (SQLite disables FK by default!)
    """
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row   # Access columns by name, not index
    conn.execute("PRAGMA foreign_keys = ON")  # Enable FK enforcement
    return conn


def init_db():
    """
    DBMS CONCEPT: DDL — Data Definition Language
    Creates all tables using CREATE TABLE IF NOT EXISTS.

    Tables created:
      1. users        — stores registered customers
      2. products     — stores product catalog
      3. orders       — stores each purchase transaction
      4. order_items  — stores individual items per order (junction table)

    Relationships (ER Diagram):
      users    1 ──< orders      (one user can have many orders)
      orders   1 ──< order_items (one order has many items)
      products 1 ──< order_items (one product can be in many orders)
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    # ─────────────────────────────────────────
    # TABLE 1: users
    # Stores all registered user accounts
    # ─────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            -- PRIMARY KEY: uniquely identifies each user
            -- AUTOINCREMENT: SQLite auto-assigns 1, 2, 3...

            username  TEXT    NOT NULL UNIQUE,
            -- NOT NULL: cannot be empty
            -- UNIQUE: no two users can have same username

            email     TEXT    NOT NULL UNIQUE,
            -- Email is also unique per user

            password  TEXT    NOT NULL,
            -- Stores hashed password (never plain text)

            address   TEXT,
            -- Optional delivery address

            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            -- Auto-records when user registered
        )
    """)

    # ─────────────────────────────────────────
    # TABLE 2: products
    # Stores the product catalog
    # ─────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            product_id   INTEGER PRIMARY KEY AUTOINCREMENT,

            name         TEXT    NOT NULL,
            description  TEXT,

            price        REAL    NOT NULL CHECK(price > 0),
            -- CHECK constraint: price must be positive

            stock        INTEGER NOT NULL DEFAULT 0 CHECK(stock >= 0),
            -- DEFAULT 0: new products start with 0 stock
            -- CHECK: stock cannot go negative

            category     TEXT,
            image_url    TEXT,

            created_at   DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # ─────────────────────────────────────────
    # TABLE 3: orders
    # Each row = one complete purchase by a user
    # ─────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id     INTEGER PRIMARY KEY AUTOINCREMENT,

            user_id      INTEGER NOT NULL,
            -- FOREIGN KEY: links to users table
            -- If user is deleted, their orders are also deleted (CASCADE)

            total_amount REAL    NOT NULL,
            status       TEXT    NOT NULL DEFAULT 'pending',
            -- Possible values: 'pending', 'confirmed', 'shipped', 'delivered'

            order_date   DATETIME DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (user_id) REFERENCES users(user_id)
                ON DELETE CASCADE
            -- CASCADE: deleting a user deletes their orders too
        )
    """)

    # ─────────────────────────────────────────
    # TABLE 4: order_items
    # Junction table — breaks Many-to-Many relationship
    # between orders and products
    # ─────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            item_id    INTEGER PRIMARY KEY AUTOINCREMENT,

            order_id   INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity   INTEGER NOT NULL CHECK(quantity > 0),
            unit_price REAL    NOT NULL,
            -- unit_price is stored at time of purchase
            -- (product price may change later, order history stays correct)

            FOREIGN KEY (order_id)   REFERENCES orders(order_id)   ON DELETE CASCADE,
            FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE RESTRICT
            -- RESTRICT: cannot delete a product if it exists in an order
        )
    """)

    conn.commit()   # Commit DDL changes to disk
    conn.close()    # Always close the connection

    print("✅ Database initialized. All 4 tables ready.")


# Run init_db when this file is executed directly
if __name__ == "__main__":
    init_db()
