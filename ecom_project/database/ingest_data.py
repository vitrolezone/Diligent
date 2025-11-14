"""Create SQLite schema and ingest generated CSVs."""

from __future__ import annotations

import csv
import sqlite3
from pathlib import Path
from typing import Iterable, Sequence

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data_generation"
DB_PATH = BASE_DIR / "ecom.db"

TABLE_DEFINITIONS = {
    "customers": """
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            city TEXT NOT NULL
        )
    """,
    "products": """
        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL
        )
    """,
    "orders": """
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            order_date TEXT NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        )
    """,
    "order_items": """
        CREATE TABLE IF NOT EXISTS order_items (
            item_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        )
    """,
    "payments": """
        CREATE TABLE IF NOT EXISTS payments (
            payment_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            payment_method TEXT NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id)
        )
    """,
}

CSV_MAPPING = {
    "customers": ("customers.csv", ["customer_id", "first_name", "last_name", "email", "city"]),
    "products": ("products.csv", ["product_id", "name", "category", "price"]),
    "orders": ("orders.csv", ["order_id", "customer_id", "order_date"]),
    "order_items": ("order_items.csv", ["item_id", "order_id", "product_id", "quantity"]),
    "payments": ("payments.csv", ["payment_id", "order_id", "amount", "payment_method"]),
}


def create_tables(conn: sqlite3.Connection) -> None:
    with conn:
        for ddl in TABLE_DEFINITIONS.values():
            conn.execute(ddl)


def clear_tables(conn: sqlite3.Connection) -> None:
    with conn:
        for table in TABLE_DEFINITIONS:
            conn.execute(f"DELETE FROM {table}")


def read_csv_rows(filename: str, columns: Sequence[str]) -> Iterable[Sequence[str]]:
    path = DATA_DIR / filename
    with path.open("r", encoding="utf-8") as file_obj:
        reader = csv.DictReader(file_obj)
        return [[row[col] for col in columns] for row in reader]


def load_table(conn: sqlite3.Connection, table: str, columns: Sequence[str], rows: Iterable[Sequence[str]]) -> None:
    placeholders = ",".join("?" for _ in columns)
    column_list = ",".join(columns)
    sql = f"INSERT INTO {table} ({column_list}) VALUES ({placeholders})"
    with conn:
        conn.executemany(sql, rows)


def main() -> None:
    conn = sqlite3.connect(DB_PATH)
    try:
        create_tables(conn)
        clear_tables(conn)
        for table, (filename, columns) in CSV_MAPPING.items():
            rows = read_csv_rows(filename, columns)
            load_table(conn, table, columns, rows)
        print(f"Loaded CSV data into {DB_PATH}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()

