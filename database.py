import aiosqlite
import asyncio

class Database:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.conn = None

    async def connect(self):
        self.conn = await aiosqlite.connect(self.db_path)
        await self.conn.execute("PRAGMA foreign_keys = ON;")

    async def disconnect(self):
        if self.conn:
            await self.conn.close()

    async def execute(self, query: str, params: tuple = ()):
        await self.conn.execute(query, params)
        await self.conn.commit()

    async def init(self):
        await self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS users 
            (
                user_id           INTEGER PRIMARY KEY,
                notification_time TEXT
            );

            CREATE TABLE IF NOT EXISTS products 
            (
                product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                link       TEXT UNIQUE NOT NULL,
                name       TEXT,
                price      INTEGER
            );

            CREATE TABLE IF NOT EXISTS follows
            (
                user_id    INTEGER,
                product_id INTEGER,
                PRIMARY KEY (user_id, product_id),
                FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE,
                FOREIGN KEY (product_id) REFERENCES products (product_id) ON DELETE CASCADE
            );
        """)
        await self.conn.commit()

    async def get_user_follows(self, user_id: int):
        async with self.conn.execute("""
            SELECT p.product_id, p.link, p.name, p.price
            FROM products p
            JOIN follows f ON p.product_id = f.product_id
            WHERE f.user_id = ?
        """, (user_id,)) as cursor:
            return await cursor.fetchall()

    async def update_price(self, product_id: int, new_price: int):
        await self.execute("""
            UPDATE products
            SET price = ?
            WHERE product_id = ?
        """, (new_price, product_id))

    async def add_user(self, user_id: int, notification_time: str = None):
        await self.execute(
            "INSERT OR IGNORE INTO users (user_id, notification_time) VALUES (?, ?)",
            (user_id, notification_time)
        )

    async def add_product(self, link: str, name: str, price: int = None) -> int:
        await self.execute(
            "INSERT OR IGNORE INTO products (link, name, price) VALUES (?, ?, ?)",
            (link, name, price)
        )
        async with self.conn.execute("SELECT product_id FROM products WHERE link = ?", (link,)) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else None

    async def add_follow(self, user_id: int, product_id: int):
        await self.execute(
            "INSERT OR IGNORE INTO follows (user_id, product_id) VALUES (?, ?)",
            (user_id, product_id)
        )

    async def get_all_products(self):
        async with self.conn.execute("SELECT product_id, link, name, price FROM products") as cursor:
            return await cursor.fetchall()

    async def get_product_followers(self, product_id: int):
        async with self.conn.execute("SELECT user_id FROM follows WHERE product_id = ?", (product_id,)) as cursor:
            rows = await cursor.fetchall()
            return [row[0] for row in rows]

