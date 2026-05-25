"""
=======================================================
  DBMS_CONCEPTS.PY — VIVA PREPARATION GUIDE
=======================================================

This file has NO runnable code.
It is a STUDY GUIDE for your DBMS viva exam.
Read it and understand every concept before your viva.

=======================================================
"""

VIVA_GUIDE = """
╔══════════════════════════════════════════════════════════════╗
║         DBMS VIVA GUIDE — Flask eCommerce Project           ║
║                  Subject: DBMS (sqlite3)                     ║
╚══════════════════════════════════════════════════════════════╝

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Q1. WHAT IS sqlite3 AND WHY DID YOU USE IT?
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

sqlite3 is:
  - A lightweight, serverless relational DBMS
  - Built into Python — no installation needed
  - Stores the entire database in ONE file (ecommerce.db)
  - Supports full SQL: SELECT, INSERT, UPDATE, DELETE
  - Perfect for projects, prototypes, and small applications

We use it instead of MySQL/PostgreSQL because:
  - No need to install a separate database server
  - Works on any machine with Python installed
  - Same SQL syntax as other RDBMS systems


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Q2. WHAT IS A PRIMARY KEY? WHERE IS IT USED?
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

PRIMARY KEY = A column that UNIQUELY identifies each row in a table.

Rules of Primary Key:
  1. MUST be UNIQUE — no two rows have same value
  2. CANNOT be NULL — must always have a value
  3. Each table has only ONE primary key
  4. Often uses AUTOINCREMENT to auto-assign values

In our project:
  Table       | Primary Key
  ------------|-------------
  users       | user_id   INTEGER PRIMARY KEY AUTOINCREMENT
  products    | product_id INTEGER PRIMARY KEY AUTOINCREMENT
  orders      | order_id  INTEGER PRIMARY KEY AUTOINCREMENT
  order_items | item_id   INTEGER PRIMARY KEY AUTOINCREMENT

AUTOINCREMENT means:
  - First row gets ID = 1
  - Second row gets ID = 2
  - SQLite automatically assigns the next number


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Q3. WHAT IS A FOREIGN KEY? WHERE IS IT USED?
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

FOREIGN KEY = A column in one table that REFERENCES the PRIMARY KEY
              of another table.

Purpose:
  - Enforces Referential Integrity
  - Prevents orphan records (orders for non-existent users)
  - Creates relationships between tables

In our project:
  orders.user_id        → REFERENCES users(user_id)
  order_items.order_id  → REFERENCES orders(order_id)
  order_items.product_id → REFERENCES products(product_id)

Example:
  orders table has user_id = 5
  → There MUST exist a user with user_id = 5 in users table
  → If not, INSERT is REJECTED by SQLite

PRAGMA foreign_keys = ON
  → SQLite has foreign keys DISABLED by default
  → We must run this every connection to enable FK enforcement


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Q4. EXPLAIN THE ER DIAGRAM OF YOUR PROJECT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Entities and Relationships:

  [USERS] ──── places ────> [ORDERS] ──── contains ────> [ORDER_ITEMS]
                                                                │
  [PRODUCTS] ──────────── appears in ─────────────────────────┘

Cardinality:
  - One USER can place MANY ORDERS        (1 : M)
  - One ORDER can have MANY ORDER_ITEMS   (1 : M)
  - One PRODUCT can appear in MANY ORDER_ITEMS (1 : M)

The ORDER_ITEMS table resolves the Many-to-Many relationship
between ORDERS and PRODUCTS.

Without order_items:
  - You couldn't have multiple products per order
  - You'd need to duplicate rows awkwardly

With order_items:
  - Each row = one product line in one order
  - Clean, normalized structure


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Q5. WHAT IS NORMALIZATION? IS YOUR DB NORMALIZED?
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Normalization = Process of organizing tables to reduce redundancy.

1NF (First Normal Form):
  ✅ All columns have atomic values (no lists/arrays in cells)
  ✅ Each row is unique (has primary key)

2NF (Second Normal Form):
  ✅ All non-key columns depend on the WHOLE primary key
  ✅ order_items.unit_price depends on (order_id + product_id)

3NF (Third Normal Form):
  ✅ No transitive dependencies
  ✅ Product name is in products table, not repeated in order_items
     (order_items only stores product_id, joins to get name)

Our project IS in 3NF ✅


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Q6. WHAT IS A TRANSACTION? SHOW WHERE YOU USE IT.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

TRANSACTION = A set of SQL operations that either ALL succeed
              or ALL fail (atomic unit).

ACID Properties:
  A — Atomicity    : All operations complete, or none do
  C — Consistency  : Database stays in valid state
  I — Isolation    : Transactions don't interfere
  D — Durability   : Committed changes are permanent

In our project (orders.py → place_order()):
  1. INSERT INTO orders          ← must succeed
  2. INSERT INTO order_items (×N) ← all must succeed
  3. UPDATE products stock (×N)   ← all must succeed

If step 3 fails (out of stock):
  → conn.rollback() undoes steps 1 and 2 also
  → Database stays clean

If all succeed:
  → conn.commit() saves everything permanently

Code:
  try:
      cursor.execute("INSERT INTO orders ...")
      cursor.execute("INSERT INTO order_items ...")
      conn.commit()    # ← COMMIT saves all
  except:
      conn.rollback()  # ← ROLLBACK undoes all


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Q7. EXPLAIN SQL JOINS USED IN YOUR PROJECT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

JOIN = Combines rows from two or more tables based on a related column.

Types used in our project:

INNER JOIN (just written as JOIN):
  Returns only rows that have MATCHING values in BOTH tables.

  -- Get orders with username:
  SELECT o.order_id, u.username
  FROM orders o
  JOIN users u ON o.user_id = u.user_id

  -- Get order items with product names:
  SELECT oi.quantity, p.name, oi.unit_price
  FROM order_items oi
  JOIN products p ON oi.product_id = p.product_id

Three-table JOIN (used in get_order_detail):
  SELECT oi.quantity, p.name, u.username
  FROM order_items oi
  JOIN products p ON oi.product_id = p.product_id
  JOIN orders o   ON oi.order_id = o.order_id
  JOIN users u    ON o.user_id = u.user_id
  WHERE o.order_id = ?


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Q8. WHAT AGGREGATE FUNCTIONS DO YOU USE?
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Aggregate functions compute a single value from multiple rows.

Function | Purpose           | Example in our project
---------|-------------------|------------------------
COUNT()  | Count rows        | COUNT(order_id) = total orders
SUM()    | Add up values     | SUM(total_amount) = total revenue
AVG()    | Calculate average | AVG(total_amount) = avg order value
MAX()    | Highest value     | MAX(price) = most expensive product
MIN()    | Lowest value      | MIN(price) = cheapest product

Used with GROUP BY:
  SELECT p.name, SUM(oi.quantity) AS total_sold
  FROM order_items oi
  JOIN products p ON oi.product_id = p.product_id
  GROUP BY p.product_id   ← groups rows per product
  ORDER BY total_sold DESC
  LIMIT 5                 ← top 5 only


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Q9. WHAT IS SQL INJECTION? HOW DO YOU PREVENT IT?
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

SQL Injection = Attacker inserts malicious SQL into user input.

Example attack:
  Username input: admin' OR '1'='1
  Bad query:  SELECT * FROM users WHERE username = 'admin' OR '1'='1'
  Result:     Returns ALL users — security breach!

Our prevention — Parameterized Queries:
  cursor.execute("SELECT * FROM users WHERE username = ?", (username,))

  The ? placeholder is never treated as SQL code.
  sqlite3 escapes the value automatically.
  Attack input becomes:  WHERE username = "admin' OR '1'='1"
  (treated as literal string, not SQL)

NEVER do this:
  cursor.execute(f"SELECT * FROM users WHERE username = '{username}'")
  ← String formatting = SQL Injection vulnerability!


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Q10. EXPLAIN ALL CONSTRAINTS USED IN YOUR TABLES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Constraint        | Where Used           | Purpose
------------------|----------------------|------------------------
PRIMARY KEY       | All 4 tables         | Uniquely identifies each row
AUTOINCREMENT     | All 4 tables         | Auto-assigns IDs (1,2,3...)
NOT NULL          | All important cols   | Prevents empty values
UNIQUE            | username, email      | No duplicate usernames/emails
CHECK(price > 0)  | products.price       | Price must be positive
CHECK(stock >= 0) | products.stock       | Stock cannot be negative
DEFAULT 0         | products.stock       | New products start at 0 stock
DEFAULT 'pending' | orders.status        | New orders start as pending
DEFAULT CURRENT_TIMESTAMP | created_at  | Auto-records creation time
FOREIGN KEY       | orders, order_items  | Links tables, enforces integrity
ON DELETE CASCADE | orders.user_id       | Delete user → delete their orders
ON DELETE RESTRICT| order_items.product_id | Can't delete product in orders


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Q11. DIFFERENCE: fetchone() vs fetchall()
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

fetchone()  → Returns ONE row (or None if no result)
              Used when: login, get product by ID, get order by ID
              Row format: sqlite3.Row object (like a dict)

fetchall()  → Returns ALL matching rows as a list
              Used when: list all products, list all orders
              Returns: List of sqlite3.Row objects

cursor.rowcount → How many rows were affected by UPDATE/DELETE
lastrowid      → The auto-generated ID of the last INSERT


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Q12. WHY STORE unit_price IN order_items?
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Problem: Product prices change over time.

If we only stored product_id in order_items and joined to products:
  - A price change in products would alter old order history
  - Customer's invoice would show wrong amount!

Solution: Store unit_price at time of purchase in order_items.
  - Order history is frozen at the original price
  - Even if product price changes, old orders show original price
  - This is called "snapshot" data — a copy at a point in time


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PROJECT SUMMARY — DBMS MODULES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

File          | DBMS Role
--------------|-----------------------------------------------
database.py   | Connection + DDL (CREATE TABLE)
users.py      | INSERT (register), SELECT WHERE (login)
products.py   | Full CRUD: INSERT, SELECT, UPDATE, DELETE
orders.py     | Transaction INSERT, Multi-table JOIN, Aggregates
cart.py       | Session-based (no DB), converts to order_items
app.py        | Flask routes calling all DBMS functions
seed_data.py  | Sample data INSERTs for all 4 tables

Tables:
  users → products → orders → order_items (junction table)

Total SQL operations:
  CREATE TABLE (×4), INSERT, SELECT, SELECT WHERE, SELECT LIKE,
  SELECT DISTINCT, SELECT JOIN (2-table, 3-table), GROUP BY,
  ORDER BY, LIMIT, UPDATE SET, UPDATE arithmetic (stock-=qty),
  DELETE, ROLLBACK, COMMIT, PRAGMA foreign_keys

"""

if __name__ == "__main__":
    print(VIVA_GUIDE)
