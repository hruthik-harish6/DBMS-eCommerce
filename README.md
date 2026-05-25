# Flask eCommerce — Pure DBMS Project (sqlite3 Only)
## Subject: Database Management Systems (DBMS)

---

## ✅ What This Project Uses
- Python + Flask (web framework)
- sqlite3 (built-in Python DBMS module)
- NO SQLAlchemy | NO ORM | NO db.Model
- Pure SQL: SELECT, INSERT, UPDATE, DELETE, JOIN

---

## 📁 Project Structure
```
ecommerce_dbms/
│
├── app.py          → Flask routes (calls DBMS functions)
├── database.py     → Connection + CREATE TABLE (DDL)
├── users.py        → INSERT (register), SELECT (login)
├── products.py     → Full CRUD on products table
├── orders.py       → Transactions, JOINs, Aggregates
├── cart.py         → Session cart + SQL design reference
├── seed_data.py    → Sample data INSERT statements
├── dbms_concepts.py → VIVA PREPARATION GUIDE (read this!)
├── requirements.txt
│
└── templates/
    ├── base.html
    ├── home.html
    ├── cart.html
    ├── auth/
    │   ├── login.html
    │   └── register.html
    ├── products/
    │   ├── list.html
    │   ├── detail.html
    │   └── add.html
    ├── orders/
    │   ├── list.html
    │   ├── detail.html
    │   └── checkout.html
    └── admin/
        └── dashboard.html
```

---

## ⚙️ Setup & Run

### Step 1: Install dependencies
```bash
pip install flask werkzeug
```

### Step 2: Run the app (auto-creates DB + tables)
```bash
python app.py
```

### Step 3: (Optional) Load sample data
```bash
python seed_data.py
```
Sample login: `alice` / `password123`

### Step 4: Open browser
```
http://127.0.0.1:5000
```

---

## 🗄️ Database Schema (4 Tables)

```sql
-- TABLE 1
CREATE TABLE users (
    user_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    username   TEXT NOT NULL UNIQUE,
    email      TEXT NOT NULL UNIQUE,
    password   TEXT NOT NULL,
    address    TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- TABLE 2
CREATE TABLE products (
    product_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL,
    description TEXT,
    price       REAL NOT NULL CHECK(price > 0),
    stock       INTEGER NOT NULL DEFAULT 0 CHECK(stock >= 0),
    category    TEXT,
    image_url   TEXT,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- TABLE 3
CREATE TABLE orders (
    order_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id      INTEGER NOT NULL,
    total_amount REAL NOT NULL,
    status       TEXT NOT NULL DEFAULT 'pending',
    order_date   DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- TABLE 4
CREATE TABLE order_items (
    item_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id   INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity   INTEGER NOT NULL CHECK(quantity > 0),
    unit_price REAL NOT NULL,
    FOREIGN KEY (order_id)   REFERENCES orders(order_id)   ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE RESTRICT
);
```

---

## 🔑 Key SQL Queries

| Operation | SQL |
|-----------|-----|
| Register  | `INSERT INTO users (username, email, password) VALUES (?, ?, ?)` |
| Login     | `SELECT * FROM users WHERE username = ?` |
| Products  | `SELECT * FROM products ORDER BY created_at DESC` |
| Search    | `SELECT * FROM products WHERE name LIKE ?` |
| Add Order | `INSERT INTO orders (user_id, total_amount) VALUES (?, ?)` |
| Add Item  | `INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES (?,?,?,?)` |
| Update Stock | `UPDATE products SET stock = stock - ? WHERE product_id = ?` |
| Order + User JOIN | `SELECT o.*, u.username FROM orders o JOIN users u ON o.user_id = u.user_id` |
| Order Items JOIN | `SELECT oi.*, p.name FROM order_items oi JOIN products p ON oi.product_id = p.product_id` |
| Revenue Total | `SELECT SUM(total_amount) FROM orders WHERE status != 'cancelled'` |

---

## 📚 VIVA Tip
Run `python dbms_concepts.py` to print the complete VIVA guide.
It covers: Primary Key, Foreign Key, JOIN, Transaction, Normalization,
Aggregate Functions, SQL Injection prevention, and more.
