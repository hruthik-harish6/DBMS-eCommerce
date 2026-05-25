"""
=======================================================
  CART.PY — Shopping Cart (Session-based, no DB table)
=======================================================

DBMS CONCEPT NOTE:
  The cart is stored in Flask SESSION (server memory), not in a
  database table. This is intentional:
    - Cart is TEMPORARY until checkout
    - Once order is placed → data moves to orders + order_items tables
    - This avoids writing/deleting incomplete order rows

  If you want a persistent cart (survives browser close),
  you would CREATE TABLE cart (...) with user_id + product_id.
  We show that alternate design at the bottom of this file.

Teacher Explanation:
  - Cart is a Python dictionary stored in Flask's session
  - Key = product_id (as string), Value = {quantity, price, name}
  - add_to_cart(), remove_from_cart(), get_cart() all operate on session
  - When user checks out → place_order() in orders.py does the DB INSERT
=======================================================
"""

from flask import session


def get_cart():
    """
    Returns the current cart from session.
    Session cart structure:
    {
        "1": {"product_id": 1, "name": "Laptop", "price": 999.99, "quantity": 2},
        "3": {"product_id": 3, "name": "Mouse",  "price": 29.99,  "quantity": 1}
    }
    """
    return session.get("cart", {})


def add_to_cart(product_id, name, price, quantity=1):
    """
    Adds a product to the session cart.
    If product already in cart, increments quantity.

    No SQL needed — this is in-memory session storage.
    """
    cart = get_cart()
    key = str(product_id)  # dict keys must be strings in session

    if key in cart:
        # Product already in cart — just increase quantity
        cart[key]["quantity"] += quantity
    else:
        # New product — add to cart
        cart[key] = {
            "product_id": product_id,
            "name":       name,
            "price":      price,
            "quantity":   quantity
        }

    session["cart"] = cart  # Save updated cart back to session
    session.modified = True  # Tell Flask the session changed


def remove_from_cart(product_id):
    """Removes a product from cart entirely."""
    cart = get_cart()
    key = str(product_id)

    if key in cart:
        del cart[key]
        session["cart"] = cart
        session.modified = True


def update_quantity(product_id, new_quantity):
    """Updates quantity. If 0 or less, removes item."""
    if new_quantity <= 0:
        remove_from_cart(product_id)
        return

    cart = get_cart()
    key = str(product_id)
    if key in cart:
        cart[key]["quantity"] = new_quantity
        session["cart"] = cart
        session.modified = True


def clear_cart():
    """Empties the cart — called after successful order placement."""
    session.pop("cart", None)


def get_cart_total():
    """Calculates total price of all items in cart."""
    cart = get_cart()
    return sum(item["price"] * item["quantity"] for item in cart.values())


def get_cart_item_count():
    """Returns total number of items (sum of quantities)."""
    cart = get_cart()
    return sum(item["quantity"] for item in cart.values())


def cart_to_order_items(cart):
    """
    Converts session cart dict to the format expected by place_order():
    [
        {"product_id": 1, "quantity": 2, "price": 999.99},
        {"product_id": 3, "quantity": 1, "price": 29.99},
    ]
    """
    return [
        {
            "product_id": int(product_id),
            "quantity":   item["quantity"],
            "price":      item["price"]
        }
        for product_id, item in cart.items()
    ]


# ──────────────────────────────────────────────────────
# ALTERNATE DESIGN: Persistent Cart in Database
# (Uncomment if teacher asks for DB-stored cart)
# ──────────────────────────────────────────────────────
"""
-- SQL to create a cart table:
CREATE TABLE IF NOT EXISTS cart (
    cart_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity   INTEGER NOT NULL DEFAULT 1,
    added_at   DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id)    REFERENCES users(user_id)    ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE,
    UNIQUE(user_id, product_id)  -- one row per user-product pair
);

-- INSERT into cart:
INSERT INTO cart (user_id, product_id, quantity) VALUES (?, ?, ?)
ON CONFLICT(user_id, product_id) DO UPDATE SET quantity = quantity + ?;

-- SELECT cart items for a user (with JOIN to get product details):
SELECT c.cart_id, c.quantity, p.name, p.price, p.image_url,
       (c.quantity * p.price) AS subtotal
FROM cart c
JOIN products p ON c.product_id = p.product_id
WHERE c.user_id = ?;

-- DELETE single item from cart:
DELETE FROM cart WHERE user_id = ? AND product_id = ?;

-- DELETE entire cart after order placed:
DELETE FROM cart WHERE user_id = ?;
"""
