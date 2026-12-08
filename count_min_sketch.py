
import hashlib
import random
from collections import Counter


# ==========================================================
# SMART MARKETPLACE
# SESSION 15 - COUNT-MIN SKETCH
# QUERY FREQUENCY ESTIMATION
# ==========================================================


# ----------------------------------------------------------
# 1. COUNT-MIN SKETCH CLASS
# ----------------------------------------------------------

class CountMinSketch:

    def __init__(self, width, depth):

        self.width = width
        self.depth = depth

        # Create a two-dimensional counter table.
        self.table = [
            [0] * width
            for _ in range(depth)
        ]

        self.total_updates = 0

    # Generate a stable hash for a query.
    def hash_query(self, query, row):

        text = str(row) + ":" + str(query)

        hashed = hashlib.sha256(
            text.encode("utf-8")
        ).digest()

        return int.from_bytes(
            hashed[:8],
            byteorder="big"
        ) % self.width

    # Add query frequency.
    def add(self, query, count=1):

        if count < 0:
            raise ValueError("Count-Min Sketch supports nonnegative updates only.")

        for row in range(self.depth):

            column = self.hash_query(query, row)

            self.table[row][column] += count

        self.total_updates += count

    # Estimate query frequency.
    def estimate(self, query):

        estimates = []

        for row in range(self.depth):

            column = self.hash_query(query, row)

            estimates.append(
                self.table[row][column]
            )

        # Minimum counter reduces overestimation.
        return min(estimates)

    # Calculate theoretical counter storage.
    def memory_bytes(self):

        # Python integers use additional memory.
        # This reports only a simple 8-byte-per-counter estimate.
        return self.width * self.depth * 8


# ----------------------------------------------------------
# 2. GENERATE MARKETPLACE SEARCH DATA
# ----------------------------------------------------------

def generate_search_data():

    random_generator = random.Random(42)

    popular_queries = [
        "mobile",
        "laptop",
        "headphones",
        "smart watch",
        "keyboard"
    ]

    rare_queries = [
        "camera lens",
        "gaming chair",
        "tablet cover",
        "printer",
        "mouse pad"
    ]

    search_events = []

    # Popular queries appear frequently.
    for query in popular_queries:

        search_events.extend(
            [query] * 1000
        )

    # Rare queries appear less frequently.
    for query in rare_queries:

        search_events.extend(
            [query] * 50
        )

    # Add other randomly selected searches.
    all_queries = popular_queries + rare_queries

    for _ in range(2000):

        search_events.append(
            random_generator.choice(all_queries)
        )

    random_generator.shuffle(search_events)

    return search_events


# ----------------------------------------------------------
# 3. EXACT FREQUENCY COUNTING
# ----------------------------------------------------------

def exact_frequency_count(search_events):

    return Counter(search_events)


# ----------------------------------------------------------
# 4. COMPARE EXACT AND ESTIMATED FREQUENCIES
# ----------------------------------------------------------

def compare_frequencies(search_events, exact_counts):

    print("\n3. QUERY FREQUENCY COMPARISON")

    print("-" * 85)

    print(
        f"{'Search Query':<20}"
        f"{'Exact Count':<15}"
        f"{'Estimated Count':<20}"
        f"{'Error':<15}"
    )

    print("-" * 85)

    sketch = CountMinSketch(
        width=200,
        depth=5
    )

    # Insert all search events.
    for query in search_events:

        sketch.add(query)

    # Compare each query.
    for query in exact_counts:

        exact = exact_counts[query]

        estimated = sketch.estimate(query)

        error = estimated - exact

        print(
            f"{query:<20}"
            f"{exact:<15}"
            f"{estimated:<20}"
            f"{error:<15}"
        )

        # Count-Min Sketch should not underestimate
        # when only nonnegative updates are used.
        assert estimated >= exact

    print("\nAll estimates are equal to or greater than exact counts.")

    return sketch


# ----------------------------------------------------------
# 5. DEMONSTRATE HASH COLLISIONS
# ----------------------------------------------------------

def test_collision():

    print("\n4. HASH COLLISION TEST")

    print("-" * 55)

    sketch = CountMinSketch(
        width=2,
        depth=2
    )

    queries = [
        "mobile",
        "laptop",
        "headphones",
        "camera",
        "keyboard",
        "tablet"
    ]

    exact_counts = Counter()

    for query in queries:

        sketch.add(query, 10)

        exact_counts[query] += 10

    print("Small sketch width:", sketch.width)

    print("Number of rows:", sketch.depth)

    print("\nQuery estimates:")

    for query in queries:

        exact = exact_counts[query]

        estimated = sketch.estimate(query)

        print(
            query,
            "| Exact:",
            exact,
            "| Estimated:",
            estimated
        )

        assert estimated >= exact

    print("\nSmall table demonstrates possible collision overestimation.")


# ----------------------------------------------------------
# 6. COMPARE DIFFERENT SKETCH SIZES
# ----------------------------------------------------------

def compare_sketch_sizes(search_events, exact_counts):

    print("\n5. DIFFERENT SKETCH SIZE COMPARISON")

    print("-" * 75)

    print(
        f"{'Width':<12}"
        f"{'Depth':<12}"
        f"{'Memory':<18}"
        f"{'Total Error':<18}"
    )

    print("-" * 75)

    configurations = [
        (10, 2),
        (50, 3),
        (100, 4),
        (200, 5)
    ]

    for width, depth in configurations:

        sketch = CountMinSketch(width, depth)

        for query in search_events:

            sketch.add(query)

        total_error = 0

        for query, exact in exact_counts.items():

            estimated = sketch.estimate(query)

            total_error += estimated - exact

        print(
            f"{width:<12}"
            f"{depth:<12}"
            f"{sketch.memory_bytes():<18}"
            f"{total_error:<18}"
        )


# ----------------------------------------------------------
# 7. TEST NONNEGATIVE UPDATE RULE
# ----------------------------------------------------------

def test_nonnegative_updates():

    print("\n6. NONNEGATIVE UPDATE TEST")

    print("-" * 55)

    sketch = CountMinSketch(
        width=20,
        depth=3
    )

    sketch.add("mobile", 10)

    sketch.add("laptop", 5)

    print("Mobile frequency:", sketch.estimate("mobile"))

    print("Laptop frequency:", sketch.estimate("laptop"))

    try:

        sketch.add("mobile", -5)

    except ValueError:

        print("Negative updates correctly rejected.")

    print("Nonnegative update test passed.")


# ----------------------------------------------------------
# 8. MAIN PROGRAM
# ----------------------------------------------------------

if __name__ == "__main__":

    print("=" * 65)

    print("SMART MARKETPLACE - SESSION 15")

    print("COUNT-MIN SKETCH QUERY FREQUENCY")

    print("=" * 65)

    # Generate search data.
    search_events = generate_search_data()

    print("\n1. SEARCH DATA")

    print("-" * 45)

    print("Total search events:", len(search_events))

    # Calculate exact frequencies.
    exact_counts = exact_frequency_count(search_events)

    print("\n2. EXACT QUERY FREQUENCIES")

    print("-" * 45)

    for query, count in exact_counts.most_common():

        print(query, ":", count)

    # Compare exact and estimated frequencies.
    compare_frequencies(
        search_events,
        exact_counts
    )

    # Test hash collisions.
    test_collision()

    # Compare sketch sizes.
    compare_sketch_sizes(
        search_events,
        exact_counts
    )

    # Test nonnegative updates.
    test_nonnegative_updates()

    print("\n7. CORRECTNESS CHECKS")

    print("-" * 45)

    print("All frequency estimates are not below exact counts.")

    print("Collision test completed.")

    print("Different sketch sizes tested.")

    print("Nonnegative update rule verified.")

    print("\n" + "=" * 65)

    print("SESSION 15 MODULE COMPLETED")

    print("=" * 65)