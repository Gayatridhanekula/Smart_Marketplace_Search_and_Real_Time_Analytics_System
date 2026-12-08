
import sqlite3
from pathlib import Path

# ==========================================
# SMART MARKETPLACE PRODUCT RECOMMENDATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "database" / "marketplace.db"


def recommend_products(product_id):

    if not DATABASE_PATH.exists():
        print("Database not found!")
        return

    connection = sqlite3.connect(str(DATABASE_PATH))
    connection.row_factory = sqlite3.Row

    # Get selected product
    selected_product = connection.execute("""
        SELECT * FROM products
        WHERE id = ?
    """, (product_id,)).fetchone()

    if selected_product is None:
        print("Product not found!")
        connection.close()
        return

    category = selected_product["category"]
    price = selected_product["price"]

    print("\nSELECTED PRODUCT")
    print("-" * 45)
    print("Product:", selected_product["title"])
    print("Category:", category)
    print("Price: ₹", price)

    # Find similar products in the same category
    recommendations = connection.execute("""
        SELECT *
        FROM products
        WHERE category = ?
        AND id != ?
        ORDER BY ABS(price - ?) ASC
        LIMIT 5
    """, (category, product_id, price)).fetchall()

    connection.close()

    print("\nRECOMMENDED PRODUCTS")
    print("=" * 50)

    if not recommendations:
        print("No similar products found.")
        return

    for index, product in enumerate(recommendations, start=1):

        print("\nRecommendation:", index)
        print("Product:", product["title"])
        print("Category:", product["category"])
        print("Price: ₹", product["price"])
        print("Stock:", product["stock"])
        print("-" * 35)

    print("\nRecommendation process completed!")


# ==========================================
# MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    print("=" * 50)
    print("SMART MARKETPLACE - PRODUCT RECOMMENDATION")
    print("=" * 50)

    try:
        product_id = int(input("Enter product ID (1-1000): "))

        recommend_products(product_id)

    except ValueError:
        print("Please enter a valid numeric product ID.")

    print("\n" + "=" * 50)
