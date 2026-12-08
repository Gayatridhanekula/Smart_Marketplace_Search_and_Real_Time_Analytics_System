
import sqlite3
from pathlib import Path
import matplotlib.pyplot as plt

# ==========================================
# SMART MARKETPLACE ANALYTICS VISUALIZATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "database" / "marketplace.db"


def visualize_analytics():

    if not DATABASE_PATH.exists():
        print("Database not found!")
        return

    connection = sqlite3.connect(str(DATABASE_PATH))

    # Check analytics table
    cursor = connection.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        AND name = 'search_analytics'
    """)

    if cursor.fetchone() is None:
        print("Search analytics table not found.")
        connection.close()
        return

    # Get average response time for each algorithm
    data = connection.execute("""
        SELECT
            algorithm,
            AVG(response_time),
            COUNT(*)
        FROM search_analytics
        GROUP BY algorithm
    """).fetchall()

    # Get recent search response times
    recent_data = connection.execute("""
        SELECT id, response_time
        FROM search_analytics
        ORDER BY id ASC
    """).fetchall()

    connection.close()

    if not data:
        print("No analytics data available.")
        print("Run search_analytics.py first.")
        return

    algorithms = [row[0] for row in data]
    average_times = [row[1] for row in data]
    search_counts = [row[2] for row in data]

    print("=" * 50)
    print("SMART MARKETPLACE ANALYTICS GRAPHS")
    print("=" * 50)

    print("\nAVERAGE SEARCH RESPONSE TIME")

    for algorithm, avg_time, count in data:
        print(algorithm, ":", round(avg_time, 4), "ms")
        print("Recorded searches:", count)

    # Graph 1: Average response time
    plt.figure(figsize=(9, 5))

    plt.bar(algorithms, average_times)

    plt.title("Average Search Response Time")
    plt.xlabel("Search Algorithm")
    plt.ylabel("Response Time (ms)")
    plt.grid(axis="y", linestyle="--", alpha=0.5)

    plt.tight_layout()
    plt.savefig(BASE_DIR / "average_search_time.png")
    plt.show()

    # Graph 2: Number of searches
    plt.figure(figsize=(9, 5))

    plt.bar(algorithms, search_counts)

    plt.title("Number of Searches Recorded")
    plt.xlabel("Search Algorithm")
    plt.ylabel("Number of Searches")
    plt.grid(axis="y", linestyle="--", alpha=0.5)

    plt.tight_layout()
    plt.savefig(BASE_DIR / "search_count.png")
    plt.show()

    # Graph 3: Search response time history
    if recent_data:

        search_ids = [row[0] for row in recent_data]
        response_times = [row[1] for row in recent_data]

        plt.figure(figsize=(10, 5))

        plt.plot(
            search_ids,
            response_times,
            marker="o"
        )

        plt.title("Search Response Time History")
        plt.xlabel("Search Record ID")
        plt.ylabel("Response Time (ms)")
        plt.grid(True, linestyle="--", alpha=0.5)

        plt.tight_layout()
        plt.savefig(BASE_DIR / "search_time_history.png")
        plt.show()

    print("\nGraphs saved successfully!")
    print("1. average_search_time.png")
    print("2. search_count.png")
    print("3. search_time_history.png")

    print("\nAnalytics visualization completed!")


if __name__ == "__main__":
    visualize_analytics()
