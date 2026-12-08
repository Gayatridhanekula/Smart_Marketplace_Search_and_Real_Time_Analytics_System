
import sqlite3
import time
from pathlib import Path

# ==========================================
# SMART MARKETPLACE OPTIMIZED SEARCH
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "database" / "marketplace.db"


def optimized_search(search_query):

    if not DATABASE_PATH.exists():
        print("ERROR: Database file not found!")
        print("Expected location:", DATABASE_PATH)
        return [], 0, 0

    connection = sqlite3.connect(str(DATABASE_PATH))
    connection.row_factory = sqlite3.Row

    # Create database index
    connection.execute("""
        CREATE INDEX IF NOT EXISTS idx_products_title_lower
        ON products(LOWER(title))
    """)

    connection.commit()

    query = search_query.lower().strip()

    if not query:
        connection.close()
        return [], 0, 0

    # Search using SQL
    start_time = time.perf_counter()

    results = connection.execute("""
        SELECT
            title,
            category,
            price,
            stock,

            CASE
                WHEN LOWER(title) = ? THEN 100
                WHEN LOWER(title) LIKE ? THEN 50
                WHEN LOWER(title) LIKE ? THEN 20
                WHEN LOWER(description) LIKE ?
                     OR LOWER(category) LIKE ? THEN 10
                ELSE 0
            END AS relevance_score

        FROM products

        WHERE
            LOWER(title) = ?
            OR LOWER(title) LIKE ?
            OR LOWER(description) LIKE ?
            OR LOWER(category) LIKE ?

        ORDER BY relevance_score DESC, title ASC

    """, (
        query,
        query + "%",
        "%" + query + "%",
        "%" + query + "%",
        "%" + query + "%",
        query,
        query + "%",
        "%" + query + "%",
        "%" + query + "%"
    )).fetchall()

    end_time = time.perf_counter()

    response_time = (end_time - start_time) * 1000

    total_products = connection.execute(
        "SELECT COUNT(*) FROM products"
    ).fetchone()[0]

    connection.close()

    return results, response_time, total_products


# ==========================================
# MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    print("=" * 50)
    print("SMART MARKETPLACE - OPTIMIZED SEARCH")
    print("=" * 50)

    search_query = input("Enter product search: ")

    results, response_time, total_products = optimized_search(
        search_query
    )

    print("\nTotal products in database:", total_products)
    print("Matching products:", len(results))

    print("\nOPTIMIZED SEARCH RESULTS")
    print("-" * 50)

    for product in results[:10]:

        print("Product:", product["title"])
        print("Category:", product["category"])
        print("Price: ₹", product["price"])
        print("Stock:", product["stock"])
        print("Relevance Score:", product["relevance_score"])
        print("-" * 30)

    print(
        "\nOptimized Search Response Time: {:.4f} ms".format(
            response_time
        )
    )

    print("=" * 50)