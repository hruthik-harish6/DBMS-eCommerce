"""
=======================================================
  SEED_DATA.PY — Sample Data using Pure SQL INSERTs
=======================================================

DBMS CONCEPT:
  This file inserts sample data into all 4 tables.
  Run this ONCE after init_db() to populate the database.

  SQL Operations used:
    - INSERT INTO users
    - INSERT INTO products
    - INSERT INTO orders
    - INSERT INTO order_items

Run: python seed_data.py
=======================================================
"""

from database import get_db_connection, init_db
from werkzeug.security import generate_password_hash


def seed():
    init_db()  # Make sure tables exist first

    conn = get_db_connection()
    cursor = conn.cursor()

    # ── Clear existing data (for fresh seed) ──
    cursor.execute("DELETE FROM order_items")
    cursor.execute("DELETE FROM orders")
    cursor.execute("DELETE FROM products")
    cursor.execute("DELETE FROM users")

    # Reset auto-increment counters
    cursor.execute("DELETE FROM sqlite_sequence WHERE name IN ('users','products','orders','order_items')")

    print("🗑  Cleared existing data...")

    # ──────────────────────────────────────────────
    # INSERT INTO users
    # ──────────────────────────────────────────────
    users_data = [
        ("alice",   "alice@example.com",   generate_password_hash("password123"), "12 MG Road, Bangalore"),
        ("bob",     "bob@example.com",     generate_password_hash("mypassword"),  "45 Andheri West, Mumbai"),
        ("charlie", "charlie@example.com", generate_password_hash("charlie123"),  "7 Connaught Place, Delhi"),
    ]

    cursor.executemany("""
        INSERT INTO users (username, email, password, address)
        VALUES (?, ?, ?, ?)
    """, users_data)

    print(f"✅ Inserted {len(users_data)} users")

    # ──────────────────────────────────────────────
    # INSERT INTO products
    # ──────────────────────────────────────────────
    products_data = [
        ("Laptop Pro 15",    "High-performance laptop with i7 processor",  75000.00, 10, "Electronics", ""),
        ("Wireless Mouse",   "Ergonomic wireless mouse with 2.4GHz",        1299.00, 50, "Electronics", ""),
        ("USB-C Hub 7-in-1", "7 ports: HDMI, USB, SD card reader",          2499.00, 30, "Electronics", ""),
        ("Python Book",      "Learn Python from basics to advanced",          599.00, 25, "Books",       ""),
        ("DBMS Textbook",    "Complete guide to Database Management Systems", 450.00, 20, "Books",       ""),
        ("Running Shoes",    "Lightweight running shoes with cushioning",    3999.00, 15, "Footwear",    ""),
        ("Office Chair",     "Ergonomic mesh chair with lumbar support",    12999.00,  5, "Furniture",   ""),
        ("Water Bottle",     "Insulated stainless steel 1L bottle",           799.00, 60, "Sports",      ""),
    ]

    cursor.executemany("""
        INSERT INTO products (name, description, price, stock, category, image_url)
        VALUES (?, ?, ?, ?, ?, ?)
    """, products_data)

    print(f"✅ Inserted {len(products_data)} products")

    # ──────────────────────────────────────────────
    # INSERT INTO orders (user_id = 1 = alice)
    # ──────────────────────────────────────────────
    cursor.execute("""
        INSERT INTO orders (user_id, total_amount, status)
        VALUES (1, 77299.00, 'delivered')
    """)
    order1_id = cursor.lastrowid

    cursor.execute("""
        INSERT INTO orders (user_id, total_amount, status)
        VALUES (2, 3049.00, 'pending')
    """)
    order2_id = cursor.lastrowid

    print(f"✅ Inserted 2 orders (IDs: {order1_id}, {order2_id})")

    # ──────────────────────────────────────────────
    # INSERT INTO order_items
    # ──────────────────────────────────────────────
    # Order 1: Laptop + Mouse
    cursor.execute("""
        INSERT INTO order_items (order_id, product_id, quantity, unit_price)
        VALUES (?, 1, 1, 75000.00)
    """, (order1_id,))

    cursor.execute("""
        INSERT INTO order_items (order_id, product_id, quantity, unit_price)
        VALUES (?, 2, 2, 1299.00)
    """, (order1_id,))

    # Order 2: USB Hub + Python Book
    cursor.execute("""
        INSERT INTO order_items (order_id, product_id, quantity, unit_price)
        VALUES (?, 3, 1, 2499.00)
    """, (order2_id,))

    cursor.execute("""
        INSERT INTO order_items (order_id, product_id, quantity, unit_price)
        VALUES (?, 4, 1, 599.00)
    """, (order2_id,))

    print("✅ Inserted order items")

    conn.commit()
    conn.close()

    print("\n🎉 Database seeded successfully!")
    print("   Login credentials:")
    print("   Username: alice    | Password: password123")
    print("   Username: bob      | Password: mypassword")
    print("   Username: charlie  | Password: charlie123")


if __name__ == "__main__":
    seed()
