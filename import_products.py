
import csv
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DATABASE_PATH = BASE_DIR / "database" / "marketplace.db"
DATA_FOLDER = BASE_DIR / "data"
CSV_PATH = DATA_FOLDER / "products.csv"

DATA_FOLDER.mkdir(exist_ok=True)

categories = [
    "Electronics",
    "Laptops",
    "Accessories",
    "Books",
    "Phones"
]

# Create 1000 sample products
with open(CSV_PATH, "w", newline="", encoding="utf-8") as file:

    writer = csv.writer(file)

    writer.writerow([
        "id", "title", "description",
        "category", "price", "stock", "version"
    ])

    for i in range(1, 1001):

        category = categories[(i - 1) % len(categories)]

        writer.writerow([
            i,
            f"Product {i}",
            f"Smart marketplace sample product {i}",
            category,
            500 + (i * 100) % 50000,
            5 + i % 50,
            1
        ])

print("1000 products CSV created successfully!")


# Import CSV into SQLite
connection = sqlite3.connect(DATABASE_PATH)

connection.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY,
        title TEXT NOT NULL,
        description TEXT,
        category TEXT,
        price REAL NOT NULL,
        stock INTEGER NOT NULL,
        version INTEGER DEFAULT 1
    )
""")

with open(CSV_PATH, "r", encoding="utf-8") as file:

    reader = csv.DictReader(file)

    for row in reader:

        connection.execute("""
            INSERT OR REPLACE INTO products
            (id, title, description, category, price, stock, version)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            int(row["id"]),
            row["title"],
            row["description"],
            row["category"],
            float(row["price"]),
            int(row["stock"]),
            int(row["version"])
        ))

connection.commit()

count = connection.execute(
    "SELECT COUNT(*) FROM products"
).fetchone()[0]

connection.close()

print("Products imported successfully!")
print("Total products in database:", count)
