"""
SwiftBite – SQLite table schemas (raw SQL, no ORM).
Called by database.py → init_db() to ensure tables exist.
"""

TABLES = {
    "users": """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            name TEXT NOT NULL,
            role TEXT NOT NULL,
            phone TEXT,
            address TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """,

    "restaurants": """
        CREATE TABLE IF NOT EXISTS restaurants (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            cuisine TEXT,
            rating REAL DEFAULT 4.0,
            delivery_time INTEGER DEFAULT 30,
            min_order INTEGER DEFAULT 150,
            owner_email TEXT,
            is_open INTEGER DEFAULT 1,
            address TEXT,
            emoji TEXT,
            description TEXT,
            total_orders INTEGER DEFAULT 0,
            revenue REAL DEFAULT 0
        )
    """,

    "menu_items": """
        CREATE TABLE IF NOT EXISTS menu_items (
            id TEXT PRIMARY KEY,
            restaurant_id TEXT,
            name TEXT NOT NULL,
            category TEXT,
            price REAL NOT NULL,
            calories INTEGER,
            is_veg INTEGER DEFAULT 1,
            emoji TEXT,
            rating REAL DEFAULT 4.0,
            description TEXT,
            is_bestseller INTEGER DEFAULT 0,
            is_available INTEGER DEFAULT 1,
            FOREIGN KEY (restaurant_id) REFERENCES restaurants(id)
        )
    """,

    "orders": """
        CREATE TABLE IF NOT EXISTS orders (
            id TEXT PRIMARY KEY,
            customer_email TEXT,
            restaurant_id TEXT,
            restaurant_name TEXT,
            items_json TEXT,
            subtotal REAL,
            delivery_fee REAL DEFAULT 40,
            tax REAL,
            discount REAL DEFAULT 0,
            total REAL,
            status TEXT DEFAULT 'Placed',
            agent_email TEXT,
            agent_name TEXT,
            delivery_address TEXT,
            promo_used TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """,

    "agents": """
        CREATE TABLE IF NOT EXISTS agents (
            email TEXT PRIMARY KEY,
            name TEXT,
            bike_number TEXT,
            is_online INTEGER DEFAULT 1,
            rating REAL DEFAULT 4.8,
            total_deliveries INTEGER DEFAULT 0,
            total_earnings REAL DEFAULT 0
        )
    """,

    "promos": """
        CREATE TABLE IF NOT EXISTS promos (
            code TEXT PRIMARY KEY,
            type TEXT,
            value REAL,
            label TEXT,
            is_active INTEGER DEFAULT 1
        )
    """,
}
