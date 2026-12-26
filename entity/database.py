"""
database.py
-----------
Helper functions that open the SQLite database and create its tables.

Only the entity package uses this module, so all SQL in the system stays
inside the data layer (see the package diagram in Chapter 3).
"""

import os
import sqlite3

# The database file is stored next to app.py, in the project root folder.
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "food_ordering.db")


def getConnection():
    """Open a new connection to the SQLite database.

    Rows are returned as sqlite3.Row objects so columns can be read by name,
    and foreign keys are switched on (SQLite turns them off by default).
    """
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initializeDatabase(seedFunction=None):
    """Create the four tables if they do not exist yet.

    seedFunction is an optional function that inserts the first users and
    menu items. It runs only when the users table is still empty.
    """
    connection = getConnection()
    try:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                user_id       INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name     TEXT NOT NULL,
                email         TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                salt          TEXT NOT NULL,
                role          TEXT NOT NULL CHECK (role IN ('Customer', 'Restaurant Manager'))
            );

            CREATE TABLE IF NOT EXISTS menu_items (
                item_id      INTEGER PRIMARY KEY AUTOINCREMENT,
                name         TEXT NOT NULL,
                description  TEXT NOT NULL DEFAULT '',
                price        REAL NOT NULL CHECK (price > 0),
                category     TEXT NOT NULL,
                is_available INTEGER NOT NULL DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS orders (
                order_id         INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id      INTEGER NOT NULL REFERENCES users(user_id),
                total_amount     REAL NOT NULL,
                delivery_address TEXT NOT NULL,
                status           TEXT NOT NULL DEFAULT 'Pending'
                                 CHECK (status IN ('Pending', 'Preparing',
                                                   'Out for Delivery', 'Delivered')),
                created_at       TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
            );

            CREATE TABLE IF NOT EXISTS order_items (
                order_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id      INTEGER NOT NULL REFERENCES orders(order_id) ON DELETE CASCADE,
                item_id       INTEGER REFERENCES menu_items(item_id) ON DELETE SET NULL,
                item_name     TEXT NOT NULL,
                quantity      INTEGER NOT NULL CHECK (quantity > 0),
                unit_price    REAL NOT NULL
            );
        """)
        isEmpty = connection.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0
        connection.commit()
    finally:
        connection.close()

    if isEmpty and seedFunction is not None:
        seedFunction()
