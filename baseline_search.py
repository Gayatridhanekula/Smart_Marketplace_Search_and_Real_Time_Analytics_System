
import sqlite3
import time
from pathlib import Path

# ==========================================
# SMART MARKETPLACE BASELINE SEARCH
# ==========================================

# Find the project folder
BASE_DIR = Path(__file__).resolve().parent

# Database location
DATABASE_PATH = BASE_DIR / "database" / "marketplace.db"


def baseline_search(search_query):

    # Check whether database exists
    if not DATABASE_PATH.exists():
        print("ERROR: Database file not found!")
        print("Expected location:", DATABASE_PATH)
        return [], 0, 0

    # Connect to database
    connection = sqlite3.connect(str(DATABASE_PATH))
    connection.row_factory = sqlite3.Row

    start_time = time.perf_counter()

    # Load products
    products = connection.execute(
        "SELECT * FROM products"
    ).fetchall()

    results = []

    query = search_query.lower().strip()

    # Search products
    for product in products:

        title = product["title"].lower()
        description = product["description"].lower()
        category = product["category"].lower()

        score = 0

        if title == query:
            score = 100

        elif title.startswith(query):
            score = 50

        elif query in title:
            score = 20

        elif query in description or query in category:
            score = 10

        if score > 0:
            results.append({
                "title": product["title"],
                "category": product["category"],
                "price": product["price"],
                "stock": product["stock"],
                "score": score
            })

    # Sort by relevance
    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    end_time = time.perf_counter()

    response_time = (end_time - start_time) * 1000

    connection.close()

    return results, response_time, len(products)


# ==========================================
# MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    print("=" * 50)
    print("SMART MARKETPLACE - BASELINE SEARCH")
    print("=" * 50)

    search_query = input("Enter product search: ")

    results, response_time, total_products = baseline_search(
        search_query
    )

    print("\nTotal products scanned:", total_products)
    print("Matching products:", len(results))

    print("\nSEARCH RESULTS")
    print("-" * 50)

    for product in results[:10]:

        print("Product:", product["title"])
        print("Category:", product["category"])
        print("Price: ₹", product["price"])
        print("Stock:", product["stock"])
        print("Relevance Score:", product["score"])
        print("-" * 30)

    print("\nSearch Response Time: {:.4f} ms".format(response_time))

    print("=" * 50)
