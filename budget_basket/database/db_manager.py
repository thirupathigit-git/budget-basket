"""
database/db_manager.py
Handles all SQLite database operations for Budget Basket.
Tables: users, products, price_history, notifications
"""

import sqlite3
import hashlib
import os
from datetime import datetime


DB_PATH = os.path.join(os.path.dirname(__file__), "budget_basket.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_db():
    """Create all required tables if they don't exist."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            user_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            username    TEXT    UNIQUE NOT NULL,
            email       TEXT    UNIQUE NOT NULL,
            first_name  TEXT    NOT NULL,
            last_name   TEXT    NOT NULL,
            password    TEXT    NOT NULL,
            created_at  TEXT    DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS products (
            product_id      TEXT    PRIMARY KEY,
            name            TEXT    NOT NULL,
            product_url     TEXT,
            cost_class1     TEXT,
            cost_class2     TEXT,
            current_price   REAL    DEFAULT 0.0,
            target_price    REAL    DEFAULT 0.0,
            notify_email    TEXT,
            notify_phone    TEXT,
            added_by        TEXT,
            added_at        TEXT    DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS price_history (
            history_id      INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id      TEXT    NOT NULL,
            platform        TEXT    NOT NULL,
            price           REAL    NOT NULL,
            recorded_at     TEXT    DEFAULT (datetime('now')),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        );

        CREATE TABLE IF NOT EXISTS notifications (
            notif_id        INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email      TEXT    NOT NULL,
            product_id      TEXT    NOT NULL,
            product_name    TEXT    NOT NULL,
            target_price    REAL    NOT NULL,
            current_price   REAL    NOT NULL,
            status          TEXT    DEFAULT 'PENDING',
            sent_at         TEXT    DEFAULT (datetime('now'))
        );
    """)
    conn.commit()
    conn.close()


# ── User operations ──────────────────────────────────────────────────────────

def hash_password(plain: str) -> str:
    return hashlib.sha256(plain.encode()).hexdigest()


def register_user(username, email, first_name, last_name, password) -> dict:
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (username,email,first_name,last_name,password) VALUES (?,?,?,?,?)",
            (username, email, first_name, last_name, hash_password(password))
        )
        conn.commit()
        return {"success": True, "message": "User registered successfully."}
    except sqlite3.IntegrityError as e:
        field = "Username" if "username" in str(e) else "Email"
        return {"success": False, "message": f"{field} already exists."}
    finally:
        conn.close()


def login_user(username, password) -> dict:
    conn = get_connection()
    cursor = conn.cursor()
    row = cursor.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username, hash_password(password))
    ).fetchone()
    conn.close()
    if row:
        return {"success": True, "user": dict(row)}
    return {"success": False, "message": "Invalid username or password."}


# ── Product operations ────────────────────────────────────────────────────────

def add_product(product_id, name, url, cost1, cost2, target, email, phone, added_by) -> dict:
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """INSERT INTO products
               (product_id,name,product_url,cost_class1,cost_class2,
                target_price,notify_email,notify_phone,added_by)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            (product_id, name, url, cost1, cost2, float(target), email, phone, added_by)
        )
        conn.commit()
        return {"success": True, "message": "Product successfully added to inventory."}
    except sqlite3.IntegrityError:
        return {"success": False, "message": "Product ID already exists."}
    finally:
        conn.close()


def update_product(product_id, name, url, cost1, cost2, target, email, phone) -> dict:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """UPDATE products SET name=?,product_url=?,cost_class1=?,cost_class2=?,
           target_price=?,notify_email=?,notify_phone=? WHERE product_id=?""",
        (name, url, cost1, cost2, float(target), email, phone, product_id)
    )
    conn.commit()
    conn.close()
    return {"success": True, "message": "Product successfully updated in inventory."}


def delete_product(product_id) -> dict:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM products WHERE product_id=?", (product_id,))
    cursor.execute("DELETE FROM price_history WHERE product_id=?", (product_id,))
    conn.commit()
    conn.close()
    return {"success": True, "message": "Product deleted from inventory."}


def get_all_products():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM products").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_product_by_id(product_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM products WHERE product_id=?", (product_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def update_current_price(product_id, price: float):
    conn = get_connection()
    conn.execute("UPDATE products SET current_price=? WHERE product_id=?", (price, product_id))
    conn.commit()
    conn.close()


# ── Price history ─────────────────────────────────────────────────────────────

def record_price(product_id, platform, price):
    conn = get_connection()
    conn.execute(
        "INSERT INTO price_history (product_id,platform,price) VALUES (?,?,?)",
        (product_id, platform, price)
    )
    conn.commit()
    conn.close()


def get_price_history(product_id):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM price_history WHERE product_id=? ORDER BY recorded_at DESC LIMIT 50",
        (product_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ── Notifications ─────────────────────────────────────────────────────────────

def add_notification(email, product_id, product_name, target, current):
    conn = get_connection()
    conn.execute(
        """INSERT INTO notifications (user_email,product_id,product_name,target_price,current_price)
           VALUES (?,?,?,?,?)""",
        (email, product_id, product_name, target, current)
    )
    conn.commit()
    conn.close()


def get_notifications(email):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM notifications WHERE user_email=? ORDER BY sent_at DESC",
        (email,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
