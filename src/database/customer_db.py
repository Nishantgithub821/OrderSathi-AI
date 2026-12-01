
import sqlite3

from src.database.db import get_connection


def initialize_customer_table():
    """Create customer table if it does not exist."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                phone TEXT,
                address TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()

    finally:
        connection.close()


def save_customer(customer_name, phone="", address=""):
    """Save a new customer."""

    customer_name = str(customer_name).strip()
    phone = str(phone).strip()
    address = str(address).strip()

    if not customer_name:
        raise ValueError("Customer name is required")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO customers
            (customer_name, phone, address)
            VALUES (?, ?, ?)
        """, (customer_name, phone or None, address or None))

        customer_id = cursor.lastrowid
        connection.commit()

        return customer_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_customers():
    """Return all customers, newest first."""

    connection = get_connection()
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                customer_id,
                customer_name,
                phone,
                address,
                created_at
            FROM customers
            ORDER BY customer_id DESC
        """)

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


def search_customer(search_text):
    """Search customers by name or phone number."""

    search_text = str(search_text).strip()

    if not search_text:
        return []

    connection = get_connection()
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                customer_id,
                customer_name,
                phone,
                address,
                created_at
            FROM customers
            WHERE customer_name LIKE ?
               OR phone LIKE ?
            ORDER BY customer_id DESC
        """, (
            f"%{search_text}%",
            f"%{search_text}%"
        ))

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()
