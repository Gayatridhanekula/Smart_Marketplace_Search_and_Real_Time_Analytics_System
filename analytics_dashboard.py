
import sqlite3
from pathlib import Path

from flask import Flask, jsonify, render_template

# ==========================================
# SMART MARKETPLACE ANALYTICS DASHBOARD
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "database" / "marketplace.db"

app = Flask(__name__)


def get_analytics_data():

    if not DATABASE_PATH.exists():
        return {
            "total_searches": 0,
            "algorithms": [],
            "average_times": [],
            "search_counts": [],
            "history_labels": [],
            "history_times": []
        }

    connection = sqlite3.connect(str(DATABASE_PATH))

    table = connection.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
          AND name = 'search_analytics'
    """).fetchone()

    if table is None:
        connection.close()
        return {
            "total_searches": 0,
            "algorithms": [],
            "average_times": [],
            "search_counts": [],
            "history_labels": [],
            "history_times": []
        }

    total_searches = connection.execute("""
        SELECT COUNT(*) FROM search_analytics
    """).fetchone()[0]

    summary = connection.execute("""
        SELECT
            algorithm,
            AVG(response_time),
            COUNT(*)
        FROM search_analytics
        GROUP BY algorithm
    """).fetchall()

    history = connection.execute("""
        SELECT search_query, algorithm, response_time
        FROM search_analytics
        ORDER BY id ASC
        LIMIT 30
    """).fetchall()

    connection.close()

    return {
        "total_searches": total_searches,
        "algorithms": [row[0] for row in summary],
        "average_times": [round(row[1], 4) for row in summary],
        "search_counts": [row[2] for row in summary],
        "history_labels": [
            row[0] + " (" + row[1] + ")" for row in history
        ],
        "history_times": [
            round(row[2], 4) for row in history
        ]
    }


@app.route("/")
def dashboard():
    return render_template("analytics_dashboard.html")


@app.route("/analytics-data")
def analytics_data():
    return jsonify(get_analytics_data())


if __name__ == "__main__":

    print("=" * 50)
    print("SMART MARKETPLACE ANALYTICS DASHBOARD")
    print("=" * 50)

    print("Database:", DATABASE_PATH)
    print("Dashboard URL: http://127.0.0.1:5001")

    app.run(debug=True, port=5001)
