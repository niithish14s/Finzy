import sqlite3

DB_NAME = "users.db"

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as db:

        # USERS
        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        """)

        # INCOME
        db.execute("""
            CREATE TABLE IF NOT EXISTS income (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                name TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT,
                date TEXT NOT NULL
            )
        """)

        # EXPENSE
        db.execute("""
            CREATE TABLE IF NOT EXISTS expense (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                name TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT,
                expense_type TEXT CHECK(expense_type IN ('DAILY','FIXED')),
                date TEXT NOT NULL
            )
        """)

        # DAILY LIMIT
        db.execute("""
            CREATE TABLE IF NOT EXISTS daily_limit (
                username TEXT PRIMARY KEY,
                amount REAL NOT NULL
            )
        """)

        # RECURRING EXPENSES
        db.execute("""
            CREATE TABLE IF NOT EXISTS recurring_expense (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                name TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT,
                day_of_month INTEGER DEFAULT 1,
                is_active INTEGER DEFAULT 1
            )
        """)
