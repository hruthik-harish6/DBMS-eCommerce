"""
=======================================================
  PRODUCTS.PY — Product Catalog (Pure sqlite3)
=======================================================

DBMS CONCEPTS COVERED:
  - INSERT INTO products    → Add new product
  - SELECT * FROM products  → Show all products
  - SELECT WHERE category   → Filter by category
  - SELECT WHERE product_id → Get single product
  - UPDATE products SET     → Edit product details / update stock
  - DELETE FROM products    → Remove product

Teacher Explanation:
  - All CRUD operations on the products table
  - CRUD = Create, Read, Update, Delete
  - Stock management uses UPDATE with arithmetic (stock - quantity)
  - We use fetchall() for lists, fetchone() for single item
=======================================================
"""

from database import get_db_connection
import sqlite3


# ──────────────────────────────────────────────────────
# CREATE — Add new product
# ──────────────────────────────────────────────────────

def add_product(name, description, price, stock, category, image_url=""):
    """
    DBMS OPERATION: INSERT INTO products

    SQL:
        INSERT INTO products (name, description, price, stock, category, image_url)
        VALUES (?, ?, ?, ?, ?, ?)
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO products (name, description, price, stock, category, image_url)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (name, description, price, stock, category, image_url))

    new_id = cursor.lastrowid  # lastrowid gives the auto-generated product_id
    conn.commit()
    conn.close()
    return new_id


# ──────────────────────────────────────────────────────
# READ — Get all products
# ──────────────────────────────────────────────────────

def get_all_products():
    """
    DBMS OPERATION: SELECT * FROM products

    SQL:
        SELECT * FROM products ORDER BY created_at DESC

    Returns a list of all products.
    fetchall() → returns all rows as a list of Row objects
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT product_id, name, description, price, stock, category, image_url, created_at
        FROM products
        ORDER BY created_at DESC
    """)

    products = cursor.fetchall()
    conn.close()
    return [dict(p) for p in products]


def get_product_by_id(product_id):
    """
    DBMS OPERATION: SELECT WHERE product_id = ?

    SQL:
        SELECT * FROM products WHERE product_id = ?

    fetchone() → returns ONE row (or None if not found)
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM products
        WHERE product_id = ?
    """, (product_id,))

    product = cursor.fetchone()
    conn.close()
    return dict(product) if product else None


def get_products_by_category(category):
    """
    DBMS OPERATION: SELECT WHERE category = ?

    SQL:
        SELECT * FROM products WHERE category = ? ORDER BY name

    Filters products by category — uses WHERE clause.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM products
        WHERE category = ?
        ORDER BY name
    """, (category,))

    products = cursor.fetchall()
    conn.close()
    return [dict(p) for p in products]


def search_products(keyword):
    """
    DBMS OPERATION: SELECT with LIKE operator

    SQL:
        SELECT * FROM products
        WHERE name LIKE ? OR description LIKE ?

    LIKE '%keyword%' means: any text containing the keyword
    % is a wildcard — matches any characters before/after
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    search_term = f"%{keyword}%"  # Wrap with % wildcards

    cursor.execute("""
        SELECT *
        FROM products
        WHERE name LIKE ? OR description LIKE ?
        ORDER BY name
    """, (search_term, search_term))

    products = cursor.fetchall()
    conn.close()
    return [dict(p) for p in products]


# ──────────────────────────────────────────────────────
# UPDATE — Edit product or adjust stock
# ──────────────────────────────────────────────────────

def update_product(product_id, name, description, price, stock, category):
    """
    DBMS OPERATION: UPDATE products SET ... WHERE product_id = ?

    SQL:
        UPDATE products
        SET name=?, description=?, price=?, stock=?, category=?
        WHERE product_id = ?

    UPDATE changes existing rows.
    WHERE clause is CRITICAL — without it, ALL rows would be updated!
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE products
        SET name        = ?,
            description = ?,
            price       = ?,
            stock       = ?,
            category    = ?
        WHERE product_id = ?
    """, (name, description, price, stock, category, product_id))

    conn.commit()
    conn.close()


def reduce_stock(product_id, quantity_sold):
    """
    DBMS OPERATION: UPDATE with arithmetic expression

    SQL:
        UPDATE products
        SET stock = stock - ?
        WHERE product_id = ?

    Called when a purchase is made.
    stock = stock - quantity_sold  → decrements directly in SQL
    CHECK constraint (stock >= 0) prevents negative stock
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE products
        SET stock = stock - ?
        WHERE product_id = ?
          AND stock >= ?
    """, (quantity_sold, product_id, quantity_sold))
    # AND stock >= ? ensures we don't go below zero

    rows_affected = cursor.rowcount  # rowcount = how many rows were updated
    conn.commit()
    conn.close()
    return rows_affected > 0  # True if stock was successfully reduced


# ──────────────────────────────────────────────────────
# DELETE — Remove product
# ──────────────────────────────────────────────────────

def delete_product(product_id):
    """
    DBMS OPERATION: DELETE FROM products WHERE product_id = ?

    SQL:
        DELETE FROM products WHERE product_id = ?

    NOTE: If product exists in order_items, deletion is RESTRICTED
    (due to FOREIGN KEY ... ON DELETE RESTRICT in schema)
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            DELETE FROM products
            WHERE product_id = ?
        """, (product_id,))

        conn.commit()
        conn.close()
        return True, "Product deleted."

    except sqlite3.IntegrityError:
        conn.close()
        return False, "Cannot delete — product exists in order history."


def get_all_categories():
    """
    DBMS OPERATION: SELECT DISTINCT — gets unique values

    SQL:
        SELECT DISTINCT category FROM products

    DISTINCT removes duplicate category names.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT DISTINCT category
        FROM products
        WHERE category IS NOT NULL
        ORDER BY category
    """)

    rows = cursor.fetchall()
    conn.close()
    return [r["category"] for r in rows]
