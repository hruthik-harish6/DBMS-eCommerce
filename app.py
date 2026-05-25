"""
=======================================================
  APP.PY — Flask Application Entry Point
=======================================================

DBMS CONCEPT NOTE:
  - Flask provides the web server (routes, HTTP, HTML)
  - sqlite3 provides the database (data storage + retrieval)
  - These are TWO separate layers:
      Presentation Layer → Flask + HTML templates
      Data Layer         → sqlite3 + ecommerce.db

Teacher Explanation:
  - @app.route("/path") maps URL to a Python function
  - Each route calls our DBMS functions (SELECT/INSERT/UPDATE/DELETE)
  - session["user_id"] tracks logged-in user (stored in cookie)
  - The actual DB work is in users.py, products.py, orders.py
=======================================================
"""

from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from database import init_db
import users as UserDB
import products as ProductDB
import orders as OrderDB
import cart as CartDB

app = Flask(__name__)
app.secret_key = "dbms_ecommerce_secret_2024"  # Required for session encryption


# ═══════════════════════════════════════════════════════
# AUTH ROUTES
# ═══════════════════════════════════════════════════════

@app.route("/")
def home():
    """Home page — shows featured products using SELECT"""
    all_products = ProductDB.get_all_products()
    categories = ProductDB.get_all_categories()
    cart_count = CartDB.get_cart_item_count()
    return render_template("home.html",
                           products=all_products,
                           categories=categories,
                           cart_count=cart_count)


@app.route("/register", methods=["GET", "POST"])
def register():
    """
    GET  → Show registration form
    POST → Execute INSERT INTO users
    """
    if request.method == "POST":
        username = request.form["username"].strip()
        email    = request.form["email"].strip()
        password = request.form["password"]
        address  = request.form.get("address", "").strip()

        success, message = UserDB.register_user(username, email, password, address)

        if success:
            flash("Registration successful! Please login.", "success")
            return redirect(url_for("login"))
        else:
            flash(message, "error")

    return render_template("auth/register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    """
    GET  → Show login form
    POST → Execute SELECT WHERE username = ? and verify password
    """
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]

        success, result = UserDB.login_user(username, password)

        if success:
            session["user_id"]  = result["user_id"]
            session["username"] = result["username"]
            flash(f"Welcome back, {username}!", "success")
            return redirect(url_for("home"))
        else:
            flash(result, "error")

    return render_template("auth/login.html")


@app.route("/logout")
def logout():
    """Clears session — logs user out"""
    CartDB.clear_cart()
    session.clear()
    flash("Logged out successfully.", "info")
    return redirect(url_for("home"))


# ═══════════════════════════════════════════════════════
# PRODUCT ROUTES
# ═══════════════════════════════════════════════════════

@app.route("/products")
def products():
    """
    Shows product listing — SELECT * FROM products
    Supports category filter — SELECT WHERE category = ?
    Supports search — SELECT WHERE name LIKE ?
    """
    category = request.args.get("category", "")
    keyword  = request.args.get("search", "")
    cart_count = CartDB.get_cart_item_count()

    if keyword:
        product_list = ProductDB.search_products(keyword)
    elif category:
        product_list = ProductDB.get_products_by_category(category)
    else:
        product_list = ProductDB.get_all_products()

    categories = ProductDB.get_all_categories()

    return render_template("products/list.html",
                           products=product_list,
                           categories=categories,
                           selected_category=category,
                           cart_count=cart_count)


@app.route("/products/<int:product_id>")
def product_detail(product_id):
    """SELECT WHERE product_id = ?"""
    product = ProductDB.get_product_by_id(product_id)
    cart_count = CartDB.get_cart_item_count()
    if not product:
        flash("Product not found.", "error")
        return redirect(url_for("products"))
    return render_template("products/detail.html", product=product, cart_count=cart_count)


@app.route("/admin/products/add", methods=["GET", "POST"])
def add_product():
    """Admin: INSERT INTO products"""
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        name        = request.form["name"]
        description = request.form["description"]
        price       = float(request.form["price"])
        stock       = int(request.form["stock"])
        category    = request.form["category"]
        image_url   = request.form.get("image_url", "")

        new_id = ProductDB.add_product(name, description, price, stock, category, image_url)
        flash(f"Product added! ID = {new_id}", "success")
        return redirect(url_for("products"))

    return render_template("products/add.html")


@app.route("/admin/products/delete/<int:product_id>", methods=["POST"])
def delete_product(product_id):
    """Admin: DELETE FROM products WHERE product_id = ?"""
    success, message = ProductDB.delete_product(product_id)
    flash(message, "success" if success else "error")
    return redirect(url_for("products"))


# ═══════════════════════════════════════════════════════
# CART ROUTES
# ═══════════════════════════════════════════════════════

@app.route("/cart")
def cart():
    """Shows current cart from session"""
    cart_data  = CartDB.get_cart()
    cart_total = CartDB.get_cart_total()
    cart_count = CartDB.get_cart_item_count()
    return render_template("cart.html",
                           cart=cart_data,
                           cart_total=cart_total,
                           cart_count=cart_count)


@app.route("/cart/add/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    """Adds product to session cart"""
    product = ProductDB.get_product_by_id(product_id)
    if not product:
        flash("Product not found.", "error")
        return redirect(url_for("products"))

    quantity = int(request.form.get("quantity", 1))
    CartDB.add_to_cart(product_id, product["name"], product["price"], quantity)
    flash(f"'{product['name']}' added to cart!", "success")
    return redirect(url_for("products"))


@app.route("/cart/remove/<int:product_id>", methods=["POST"])
def remove_from_cart(product_id):
    """Removes item from session cart"""
    CartDB.remove_from_cart(product_id)
    return redirect(url_for("cart"))


# ═══════════════════════════════════════════════════════
# ORDER ROUTES
# ═══════════════════════════════════════════════════════

@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    """
    GET  → Show checkout page
    POST → place_order() executes:
             INSERT INTO orders + INSERT INTO order_items (TRANSACTION)
    """
    if "user_id" not in session:
        flash("Please login to checkout.", "warning")
        return redirect(url_for("login"))

    cart_data  = CartDB.get_cart()
    cart_total = CartDB.get_cart_total()

    if not cart_data:
        flash("Your cart is empty.", "warning")
        return redirect(url_for("cart"))

    if request.method == "POST":
        cart_items = CartDB.cart_to_order_items(cart_data)
        success, result = OrderDB.place_order(session["user_id"], cart_items)

        if success:
            CartDB.clear_cart()
            flash(f"Order #{result} placed successfully!", "success")
            return redirect(url_for("order_detail", order_id=result))
        else:
            flash(f"Order failed: {result}", "error")

    return render_template("orders/checkout.html",
                           cart=cart_data,
                           cart_total=cart_total)


@app.route("/orders")
def my_orders():
    """
    SELECT orders WHERE user_id = ? with JOIN and COUNT
    """
    if "user_id" not in session:
        return redirect(url_for("login"))

    orders = OrderDB.get_orders_by_user(session["user_id"])
    cart_count = CartDB.get_cart_item_count()
    return render_template("orders/list.html", orders=orders, cart_count=cart_count)


@app.route("/orders/<int:order_id>")
def order_detail(order_id):
    """SELECT order with JOIN to products (3-table join)"""
    if "user_id" not in session:
        return redirect(url_for("login"))

    detail = OrderDB.get_order_detail(order_id)
    cart_count = CartDB.get_cart_item_count()
    if not detail:
        flash("Order not found.", "error")
        return redirect(url_for("my_orders"))

    return render_template("orders/detail.html", detail=detail, cart_count=cart_count)


@app.route("/orders/<int:order_id>/cancel", methods=["POST"])
def cancel_order(order_id):
    """UPDATE orders SET status='cancelled' + restore stock"""
    success, message = OrderDB.cancel_order(order_id)
    flash(message, "success" if success else "error")
    return redirect(url_for("order_detail", order_id=order_id))


@app.route("/admin/dashboard")
def admin_dashboard():
    """Admin: aggregate SELECT with SUM, COUNT, AVG"""
    if "user_id" not in session:
        return redirect(url_for("login"))

    all_orders = OrderDB.get_all_orders()
    summary    = OrderDB.get_sales_summary()
    all_users  = UserDB.get_all_users()
    cart_count = CartDB.get_cart_item_count()

    return render_template("admin/dashboard.html",
                           orders=all_orders,
                           summary=summary,
                           users=all_users,
                           cart_count=cart_count)


# ═══════════════════════════════════════════════════════
# APP STARTUP
# ═══════════════════════════════════════════════════════

if __name__ == "__main__":
    init_db()        # CREATE TABLE IF NOT EXISTS (runs DDL)
    app.run(debug=True)
