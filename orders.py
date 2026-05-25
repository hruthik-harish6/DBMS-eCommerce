"""
=======================================================
  ORDERS.PY — Orders & Cart (Pure sqlite3)
=======================================================

DBMS CONCEPTS COVERED:
  - Transaction Management    → BEGIN / COMMIT / ROLLBACK
  - Multi-table INSERT        → Insert into orders + order_items
  - JOIN queries              → orders JOIN users JOIN order_items
  - Aggregate functions       → SUM(), COUNT()
  - Subqueries                → SELECT inside SELECT
  - Cascade effects           → Deleting order removes its items

Teacher Explanation:
  - An "order" involves TWO tables: orders and order_items
  - We use a TRANSACTION so both inserts succeed or both fail
  - JOIN combines data from multiple tables using shared keys
  - SUM() and COUNT() are SQL aggregate functions
=======================================================
"""

from database import get_db_connection
from products import reduce_stock
import sqlite3


# ──────────────────────────────────────────────────────
# PLACE ORDER — Insert into orders + order_items
# Uses a TRANSACTION (all-or-nothing)
# ──────────────────────────────────────────────────────

def place_order(user_id, cart_items):
    """
    DBMS CONCEPT: TRANSACTION

    A transaction ensures that EITHER:
      - All INSERTs succeed → commit
      - OR any failure → rollback (undo everything)

    This prevents partial orders (order exists but no items, etc.)

    cart_items format:
        [
          {"product_id": 1, "quantity": 2, "price": 499.99},
          {"product_id": 3, "quantity": 1, "price": 199.00},
        ]

    SQL Steps:
      1. Calculate total_amount (Python)
      2. INSERT INTO orders (user_id, total_amount) → get order_id
      3. For each item: INSERT INTO order_items (order_id, product_id, quantity, unit_price)
      4. UPDATE products stock for each item
      5. COMMIT if all succeeded, ROLLBACK on any error
    """
    if not cart_items:
        return False, "Cart is empty."

    # Step 1: Calculate total amount
    total_amount = sum(item["price"] * item["quantity"] for item in cart_items)

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # ── BEGIN TRANSACTION (implicit in sqlite3) ──

        # Step 2: INSERT main order record
        cursor.execute("""
            INSERT INTO orders (user_id, total_amount, status)
            VALUES (?, ?, 'pending')
        """, (user_id, total_amount))

        order_id = cursor.lastrowid  # Get the auto-generated order_id
        # lastrowid is crucial — we need it to link order_items

        # Step 3: INSERT each cart item into order_items
        for item in cart_items:
            cursor.execute("""
                INSERT INTO order_items (order_id, product_id, quantity, unit_price)
                VALUES (?, ?, ?, ?)
            """, (order_id, item["product_id"], item["quantity"], item["price"]))
            # Each item gets its own row in order_items table

        # Step 4: UPDATE stock for each product
        for item in cart_items:
            cursor.execute("""
                UPDATE products
                SET stock = stock - ?
                WHERE product_id = ? AND stock >= ?
            """, (item["quantity"], item["product_id"], item["quantity"]))

            if cursor.rowcount == 0:
                # Stock update failed (out of stock)
                raise ValueError(f"Product {item['product_id']} out of stock.")

        # Step 5: COMMIT — saves all changes permanently
        conn.commit()
        conn.close()
        return True, order_id

    except Exception as e:
        # ROLLBACK — undoes ALL changes if anything went wrong
        conn.rollback()
        conn.close()
        return False, str(e)


# ──────────────────────────────────────────────────────
# GET USER ORDERS — SELECT with JOIN
# ──────────────────────────────────────────────────────

def get_orders_by_user(user_id):
    """
    DBMS OPERATION: SELECT with JOIN + ORDER BY

    SQL:
        SELECT o.order_id, o.total_amount, o.status, o.order_date,
               COUNT(oi.item_id) AS item_count
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        WHERE o.user_id = ?
        GROUP BY o.order_id
        ORDER BY o.order_date DESC

    JOIN combines orders and order_items using order_id (Foreign Key)
    GROUP BY + COUNT() tells us how many items per order
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            o.order_id,
            o.total_amount,
            o.status,
            o.order_date,
            COUNT(oi.item_id) AS item_count
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        WHERE o.user_id = ?
        GROUP BY o.order_id
        ORDER BY o.order_date DESC
    """, (user_id,))

    orders = cursor.fetchall()
    conn.close()
    return [dict(o) for o in orders]


def get_order_detail(order_id):
    """
    DBMS OPERATION: Multi-table JOIN (3 tables)

    SQL:
        SELECT oi.item_id, oi.quantity, oi.unit_price,
               p.name AS product_name, p.category,
               (oi.quantity * oi.unit_price) AS subtotal
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        WHERE oi.order_id = ?

    Joins order_items with products to show product names.
    Calculates subtotal per line item using arithmetic in SELECT.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    # Get order header
    cursor.execute("""
        SELECT o.order_id, o.user_id, o.total_amount, o.status, o.order_date,
               u.username, u.email
        FROM orders o
        JOIN users u ON o.user_id = u.user_id
        WHERE o.order_id = ?
    """, (order_id,))
    order = cursor.fetchone()

    # Get order line items (JOIN 3 tables)
    cursor.execute("""
        SELECT
            oi.item_id,
            oi.quantity,
            oi.unit_price,
            p.name         AS product_name,
            p.category,
            p.image_url,
            (oi.quantity * oi.unit_price) AS subtotal
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        WHERE oi.order_id = ?
    """, (order_id,))
    items = cursor.fetchall()

    conn.close()

    if not order:
        return None

    return {
        "order":  dict(order),
        "items": [dict(i) for i in items]
    }


def get_all_orders():
    """
    DBMS OPERATION: SELECT ALL orders with JOIN to users

    SQL:
        SELECT o.*, u.username
        FROM orders o
        JOIN users u ON o.user_id = u.user_id
        ORDER BY o.order_date DESC

    Used by admin to see ALL orders from ALL users.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            o.order_id,
            o.total_amount,
            o.status,
            o.order_date,
            u.username,
            u.email
        FROM orders o
        JOIN users u ON o.user_id = u.user_id
        ORDER BY o.order_date DESC
    """)

    orders = cursor.fetchall()
    conn.close()
    return [dict(o) for o in orders]


def update_order_status(order_id, new_status):
    """
    DBMS OPERATION: UPDATE orders SET status = ?

    SQL:
        UPDATE orders SET status = ? WHERE order_id = ?

    Valid statuses: 'pending', 'confirmed', 'shipped', 'delivered', 'cancelled'
    """
    valid_statuses = ["pending", "confirmed", "shipped", "delivered", "cancelled"]
    if new_status not in valid_statuses:
        return False, "Invalid status."

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE orders
        SET status = ?
        WHERE order_id = ?
    """, (new_status, order_id))

    conn.commit()
    conn.close()
    return True, f"Order updated to '{new_status}'."


def cancel_order(order_id):
    """
    DBMS OPERATION: UPDATE status + restore stock

    1. Set order status = 'cancelled'
    2. Restore stock for each item using UPDATE products

    SQL for stock restore:
        UPDATE products SET stock = stock + ? WHERE product_id = ?
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # Check order exists and is cancellable
        cursor.execute("SELECT status FROM orders WHERE order_id = ?", (order_id,))
        order = cursor.fetchone()

        if not order:
            return False, "Order not found."
        if order["status"] not in ("pending", "confirmed"):
            return False, "Only pending/confirmed orders can be cancelled."

        # Get items to restore stock
        cursor.execute("""
            SELECT product_id, quantity
            FROM order_items
            WHERE order_id = ?
        """, (order_id,))
        items = cursor.fetchall()

        # Restore stock for each item
        for item in items:
            cursor.execute("""
                UPDATE products
                SET stock = stock + ?
                WHERE product_id = ?
            """, (item["quantity"], item["product_id"]))

        # Update order status to cancelled
        cursor.execute("""
            UPDATE orders
            SET status = 'cancelled'
            WHERE order_id = ?
        """, (order_id,))

        conn.commit()
        conn.close()
        return True, "Order cancelled and stock restored."

    except Exception as e:
        conn.rollback()
        conn.close()
        return False, str(e)


# ──────────────────────────────────────────────────────
# AGGREGATE QUERIES — Dashboard / Reports
# ──────────────────────────────────────────────────────

def get_sales_summary():
    """
    DBMS OPERATION: Aggregate functions — SUM, COUNT, AVG

    SQL:
        SELECT
            COUNT(order_id)      AS total_orders,
            SUM(total_amount)    AS total_revenue,
            AVG(total_amount)    AS avg_order_value
        FROM orders
        WHERE status != 'cancelled'

    Aggregate functions compute summary statistics across rows.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            COUNT(order_id)           AS total_orders,
            COALESCE(SUM(total_amount), 0)  AS total_revenue,
            COALESCE(AVG(total_amount), 0)  AS avg_order_value
        FROM orders
        WHERE status != 'cancelled'
    """)

    summary = cursor.fetchone()

    # Top selling products
    cursor.execute("""
        SELECT
            p.name,
            SUM(oi.quantity)                    AS total_sold,
            SUM(oi.quantity * oi.unit_price)    AS revenue
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        JOIN orders o ON oi.order_id = o.order_id
        WHERE o.status != 'cancelled'
        GROUP BY p.product_id
        ORDER BY total_sold DESC
        LIMIT 5
    """)

    top_products = cursor.fetchall()
    conn.close()

    return {
        "summary":      dict(summary),
        "top_products": [dict(p) for p in top_products]
    }
