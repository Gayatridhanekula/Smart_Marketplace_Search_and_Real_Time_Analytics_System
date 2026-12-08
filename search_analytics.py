
import sqlite3
from pathlib import Path
from datetime import datetime

from baseline_search import baseline_search
from optimized_search import optimized_search

# ==========================================
# SMART MARKETPLACE SEARCH ANALYTICS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "database" / "marketplace.db"


def create_analytics_table():

    connection = sqlite3.connect(str(DATABASE_PATH))

    connection.execute("""
        CREATE TABLE IF NOT EXISTS search_analytics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            search_query TEXT,
            algorithm TEXT,
            result_count INTEGER,
            response_time REAL,
            search_date TEXT
        )
    """)

    connection.commit()
    connection.close()


def save_search_analytics(query, algorithm, count, response_time):

    connection = sqlite3.connect(str(DATABASE_PATH))

    connection.execute("""
        INSERT INTO search_analytics
        (search_query, algorithm, result_count, response_time, search_date)
        VALUES (?, ?, ?, ?, ?)
    """, (
        query,
        algorithm,
        count,
        response_time,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    connection.commit()
    connection.close()


def show_analytics():

    connection = sqlite3.connect(str(DATABASE_PATH))

    total_searches = connection.execute("""
        SELECT COUNT(*) FROM search_analytics
    """).fetchone()[0]

    print("\nSEARCH ANALYTICS REPORT")
    print("-" * 50)

    print("Total searches recorded:", total_searches)

    if total_searches == 0:
        print("No search records available.")
        connection.close()
        return

    rows = connection.execute("""
        SELECT
            algorithm,
            COUNT(*) AS searches,
            AVG(response_time) AS average_time,
            SUM(result_count) AS total_results
        FROM search_analytics
        GROUP BY algorithm
    """).fetchall()

    for row in rows:

        print("\nAlgorithm:", row[0])
        print("Searches recorded:", row[1])
        print("Average response time: {:.4f} ms".format(row[2]))
        print("Total matching results:", row[3])

    print("\nRECENT SEARCH ACTIVITY")
    print("-" * 50)

    recent_searches = connection.execute("""
        SELECT search_query, algorithm, result_count,
               response_time, search_date
        FROM search_analytics
        ORDER BY id DESC
        LIMIT 10
    """).fetchall()

    for row in recent_searches:

        print("\nSearch:", row[0])
        print("Algorithm:", row[1])
        print("Matching products:", row[2])
        print("Response time: {:.4f} ms".format(row[3]))
        print("Date:", row[4])

    connection.close()


# ==========================================
# MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    print("=" * 50)
    print("SMART MARKETPLACE - SEARCH ANALYTICS")
    print("=" * 50)

    create_analytics_table()

    search_query = input("Enter product search: ").strip()

    if not search_query:
        print("Please enter a search query.")

    else:

        # Run baseline search
        baseline_results, baseline_time, _ = baseline_search(
            search_query
        )

        save_search_analytics(
            search_query,
            "Baseline",
            len(baseline_results),
            baseline_time
        )

        # Run optimized search
        optimized_results, optimized_time, _ = optimized_search(
            search_query
        )

        save_search_analytics(
            search_query,
            "Optimized",
            len(optimized_results),
            optimized_time
        )

        print("\nSearch activity saved successfully!")

        show_analytics()

    print("\n" + "=" * 50)
    print("SEARCH ANALYTICS COMPLETED")
    print("=" * 50)
