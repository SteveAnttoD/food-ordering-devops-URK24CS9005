import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "food.db"


def connect_db():

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def init_db():

    with connect_db() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS menu (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                price INTEGER NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                food_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                total INTEGER NOT NULL,
                status TEXT DEFAULT 'Confirmed',
                FOREIGN KEY(food_id) REFERENCES menu(id)
            )
        """)

        foods = [
            ("Chicken Biryani", 150),
            ("Pizza", 200),
            ("Burger", 100),
            ("Fried Rice", 120),
            ("Dosa", 60),
            ("Noodles", 110)
        ]

        conn.executemany(
            "INSERT OR IGNORE INTO menu(name, price) VALUES (?, ?)",
            foods
        )