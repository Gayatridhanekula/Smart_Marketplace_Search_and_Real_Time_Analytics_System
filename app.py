
import sqlite3
from pathlib import Path

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session
)

# ==========================================
# SMART MARKETPLACE
# SEARCH AND REAL-TIME ANALYTICS SYSTEM
# ==========================================

app = Flask(__name__)

app.secret_key = "smart_marketplace_secret_key"

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "database" / "marketplace.db"


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_database_connection():

    connection = sqlite3.connect(str(DATABASE_PATH))
    connection.row_factory = sqlite3.Row

    return connection


# ==========================================
# HOME PAGE AND PRODUCT SEARCH
# ==========================================

@app.route("/")
def home():

    connection = get_database_connection()

    search_query = request.args.get("q", "").strip()

    selected_categories = request.args.getlist("category")

    max_price = request.args.get("max_price", "").strip()

    query = "SELECT * FROM products WHERE 1=1"

    parameters = []

    if search_query:

        query += """
            AND (
                LOWER(title) LIKE ?
                OR LOWER(description) LIKE ?
                OR LOWER(category) LIKE ?
            )
        """

        search_pattern = "%" + search_query.lower() + "%"

        parameters.extend([
            search_pattern,
            search_pattern,
            search_pattern
        ])

    if selected_categories:

        placeholders = ",".join(
            ["?"] * len(selected_categories)
        )

        query += f" AND category IN ({placeholders})"

        parameters.extend(selected_categories)

    if max_price:

        try:
            query += " AND price <= ?"
            parameters.append(float(max_price))

        except ValueError:
            max_price = ""

    query += " ORDER BY id ASC"

    products = connection.execute(
        query,
        parameters
    ).fetchall()

    categories = connection.execute("""
        SELECT DISTINCT category
        FROM products
        ORDER BY category
    """).fetchall()

    connection.close()

    return render_template(
        "index.html",
        products=products,
        categories=categories,
        q=search_query,
        selected_categories=selected_categories,
        max_price=max_price
    )


# ==========================================
# ADD TO CART
# ==========================================

@app.route("/add_to_cart/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):

    connection = get_database_connection()

    product = connection.execute(
        "SELECT * FROM products WHERE id = ?",
        (product_id,)
    ).fetchone()

    connection.close()

    if product is None:
        return "Product not found", 404

    cart = session.get("cart", {})

    product_key = str(product_id)

    current_quantity = cart.get(product_key, 0)

    if current_quantity < product["stock"]:

        cart[product_key] = current_quantity + 1

    session["cart"] = cart

    return redirect(url_for("home"))


# ==========================================
# VIEW SHOPPING CART
# ==========================================

@app.route("/cart")
def view_cart():

    cart = session.get("cart", {})

    cart_items = []

    total = 0

    connection = get_database_connection()

    for product_id, quantity in cart.items():

        product = connection.execute(
            "SELECT * FROM products WHERE id = ?",
            (int(product_id),)
        ).fetchone()

        if product:

            subtotal = product["price"] * quantity

            total += subtotal

            cart_items.append({
                "id": product["id"],
                "title": product["title"],
                "price": product["price"],
                "quantity": quantity,
                "subtotal": subtotal,
                "stock": product["stock"]
            })

    connection.close()

    return render_template(
        "cart.html",
        cart_items=cart_items,
        total=total,
        cart_total=total
    )


# ==========================================
# UPDATE CART QUANTITY
# ==========================================

@app.route(
    "/update_cart/<int:product_id>",
    methods=["POST"]
)
def update_cart(product_id):

    cart = session.get("cart", {})

    product_key = str(product_id)

    try:

        quantity = int(request.form.get("quantity", 1))

        connection = get_database_connection()

        product = connection.execute(
            "SELECT stock FROM products WHERE id = ?",
            (product_id,)
        ).fetchone()

        connection.close()

        if product and 0 < quantity <= product["stock"]:

            cart[product_key] = quantity

        elif quantity <= 0:

            cart.pop(product_key, None)

    except ValueError:
        pass

    session["cart"] = cart

    return redirect(url_for("view_cart"))


# ==========================================
# REMOVE PRODUCT FROM CART
# ==========================================

@app.route(
    "/remove_from_cart/<int:product_id>",
    methods=["POST"]
)
def remove_from_cart(product_id):

    cart = session.get("cart", {})

    cart.pop(str(product_id), None)

    session["cart"] = cart

    return redirect(url_for("view_cart"))


# ==========================================
# PRODUCT RECOMMENDATIONS
# ==========================================

@app.route("/recommendations/<int:product_id>")
def product_recommendations(product_id):

    connection = get_database_connection()

    selected_product = connection.execute("""
        SELECT *
        FROM products
        WHERE id = ?
    """, (product_id,)).fetchone()

    if selected_product is None:

        connection.close()

        return "Product not found", 404

    recommendations = connection.execute("""
        SELECT *
        FROM products
        WHERE category = ?
        AND id != ?
        ORDER BY ABS(price - ?) ASC
        LIMIT 5
    """, (
        selected_product["category"],
        product_id,
        selected_product["price"]
    )).fetchall()

    connection.close()

    return render_template(
        "recommendations.html",
        selected_product=selected_product,
        recommendations=recommendations
    )


# ==========================================
# RUN FLASK APPLICATION
# ==========================================

if __name__ == "__main__":

    print("=" * 50)
    print("SMART MARKETPLACE")
    print("SEARCH AND REAL-TIME ANALYTICS SYSTEM")
    print("=" * 50)

    print("Website: http://127.0.0.1:5000")

    app.run(debug=True)

