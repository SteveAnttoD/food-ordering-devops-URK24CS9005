import sqlite3
from pathlib import Path
from contextlib import contextmanager
from werkzeug.security import generate_password_hash
import os

DB = Path(__file__).with_name('food.db')

@contextmanager
def connect_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys=ON')
    try:
        with conn:
            yield conn
    finally:
        conn.close()

def init_db():
    with connect_db() as c:
        columns = {r['name'] for r in c.execute('PRAGMA table_info(menu)')}
        if columns and 'restaurant_id' not in columns:
            raise RuntimeError('Old database detected. Back up and rename database/food.db first.')
        c.executescript('''
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL, phone TEXT NOT NULL DEFAULT '', role TEXT NOT NULL DEFAULT 'customer');
        CREATE TABLE IF NOT EXISTS restaurants(id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, location TEXT NOT NULL, description TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS menu(id INTEGER PRIMARY KEY, restaurant_id INTEGER NOT NULL REFERENCES restaurants(id), name TEXT NOT NULL, description TEXT NOT NULL, price INTEGER NOT NULL CHECK(price>0));
        CREATE TABLE IF NOT EXISTS cart(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id), food_id INTEGER NOT NULL REFERENCES menu(id), quantity INTEGER NOT NULL CHECK(quantity BETWEEN 1 AND 99), UNIQUE(user_id,food_id));
        CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id), total INTEGER NOT NULL, address TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'Pending payment', delivery_person TEXT, delivery_phone TEXT, delivery_status TEXT NOT NULL DEFAULT 'Unassigned');
        CREATE TABLE IF NOT EXISTS order_items(id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL REFERENCES orders(id), food_id INTEGER NOT NULL REFERENCES menu(id), name TEXT NOT NULL, quantity INTEGER NOT NULL, price INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS payments(id INTEGER PRIMARY KEY, order_id INTEGER UNIQUE NOT NULL REFERENCES orders(id), amount INTEGER NOT NULL, status TEXT NOT NULL);
        ''')
        c.executemany('INSERT OR IGNORE INTO restaurants VALUES(?,?,?,?)', [(1,'Spice Kitchen','Coimbatore','Indian cuisine'),(2,'Food Corner','Coimbatore','Fast food and snacks')])
        c.executemany('INSERT OR IGNORE INTO menu VALUES(?,?,?,?,?)', [(1,1,'Chicken Biryani','Spiced rice with chicken',150),(2,2,'Pizza','Cheese and vegetable pizza',200),(3,2,'Burger','Classic burger',100),(4,1,'Fried Rice','Seasoned rice and vegetables',120),(5,1,'Dosa','Crispy rice crepe',60),(6,2,'Noodles','Stir-fried noodles',110)])
        password = os.getenv('ADMIN_PASSWORD')
        if password and not c.execute("SELECT 1 FROM users WHERE email='admin@example.com'").fetchone():
            c.execute('INSERT INTO users(name,email,password_hash,role) VALUES(?,?,?,?)',('Administrator','admin@example.com',generate_password_hash(password),'admin'))