
import sqlite3
from pathlib import Path
from flask import Flask, request, jsonify
from datetime import datetime

# ==========================================
# SMART MARKETPLACE SEARCH API
# ==========================================

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "database" / "marketplace.db"


def search_products(query):

    connection = sqlite3.connect(str(DATABASE_PATH))
    connection.row_factory = sqlite3.Row

    start_time = datetime.now()

    search_pattern = "%" + query.lower().strip() + "%"

    results = connection.execute("""
        SELECT
            id,
            title,
            description,
            category,
            price,
            stock,
            version
        FROM products
        WHERE
            LOWER(title) LIKE ?
            OR LOWER(description) LIKE ?
            OR LOWER(category) LIKE ?
        ORDER BY
            CASE
                WHEN LOWER(title) = ? THEN 1
                WHEN LOWER(title) LIKE ? THEN 2
                ELSE 3
            END,
            title ASC
        LIMIT 50
    """, (
        search_pattern,
        search_pattern,
        search_pattern,
        query.lower().strip(),
        query.lower().strip() + "%"
    )).fetchall()

    response_time = (
        datetime.now() - start_time
    ).total_seconds() * 1000

    connection.close()

    return results, response_time


@app.route("/")
def home():

    return jsonify({
        "project": "Smart Marketplace Search API",
        "status": "Running",
        "endpoints": {
            "search": "/api/search?q=product",
            "products": "/api/products"
        }
    })


@app.route("/api/search")
def api_search():

    query = request.args.get("q", "").strip()

    if not query:

        return jsonify({
            "status": "error",
            "message": "Please provide a search query."
        }), 400

    results, response_time = search_products(query)

    products = []

    for product in results:

        products.append({
            "id": product["id"],
            "title": product["title"],
            "description": product["description"],
            "category": product["category"],
            "price": product["price"],
            "stock": product["stock"],
            "version": product["version"]
        })

    return jsonify({
        "status": "success",
        "search_query": query,
        "total_results": len(products),
        "response_time_ms": round(response_time, 4),
        "timestamp": datetime.now().isoformat(),
        "products": products
    })


@app.route("/api/products")
def api_products():

    connection = sqlite3.connect(str(DATABASE_PATH))
    connection.row_factory = sqlite3.Row

    products = connection.execute("""
        SELECT * FROM products
        LIMIT 100
    """).fetchall()

    total = connection.execute(
        "SELECT COUNT(*) FROM products"
    ).fetchone()[0]

    connection.close()

    return jsonify({
        "status": "success",
        "total_products_in_database": total,
        "products_returned": len(products),
        "products": [dict(product) for product in products]
    })


if __name__ == "__main__":

    print("=" * 50)
    print("SMART MARKETPLACE SEARCH API")
    print("=" * 50)

    print("API Server: http://127.0.0.1:5002")
    print("Search API: http://127.0.0.1:5002/api/search?q=product")
    print("Products API: http://127.0.0.1:5002/api/products")

    app.run(debug=True, port=5002)
