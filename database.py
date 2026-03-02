import sqlite3
from flask import g
import os

DATABASE = 'retail.db'

SCHEMA = """
CREATE TABLE IF NOT EXISTS products (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL,
    price       REAL NOT NULL,
    stock       INTEGER NOT NULL DEFAULT 0,
    category    TEXT NOT NULL,
    description TEXT DEFAULT '',
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS sales (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id    INTEGER NOT NULL,
    quantity      INTEGER NOT NULL,
    total_price   REAL NOT NULL,
    customer_name TEXT DEFAULT 'Walk-in',
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(id)
);
"""

SEED_DATA = """
INSERT OR IGNORE INTO products (id, name, price, stock, category, description) VALUES
(1,  'Laptop Pro 15"',       1299.99, 25,  'Electronics',  'High performance laptop'),
(2,  'Wireless Mouse',         29.99, 80,  'Electronics',  'Ergonomic wireless mouse'),
(3,  'USB-C Hub',              49.99, 50,  'Electronics',  '7-in-1 USB-C hub'),
(4,  'Desk Lamp LED',          39.99, 35,  'Office',       'Adjustable LED desk lamp'),
(5,  'Notebook A5',             8.99, 120, 'Stationery',   'Premium lined notebook'),
(6,  'Coffee Mug',             14.99, 7,   'Kitchen',      'Ceramic coffee mug'),
(7,  'Mechanical Keyboard',   119.99, 18,  'Electronics',  'Tactile mechanical keyboard'),
(8,  'Monitor Stand',          55.99, 9,   'Office',       'Adjustable monitor riser'),
(9,  'Hand Sanitiser',          4.99, 200, 'Health',       '500ml hand sanitiser'),
(10, 'Blue Pen Pack',           5.99, 5,   'Stationery',   'Pack of 10 blue pens');
"""


def get_db():
    from flask import current_app
    if 'db' not in g:
        g.db = sqlite3.connect(DATABASE, detect_types=sqlite3.PARSE_DECLTYPES)
        g.db.row_factory = sqlite3.Row
    return g.db


def init_db():
    from flask import current_app
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    db.executescript(SEED_DATA)
    db.commit()
    db.close()
