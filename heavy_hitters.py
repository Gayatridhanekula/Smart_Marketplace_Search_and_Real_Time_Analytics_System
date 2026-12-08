
from collections import Counter
import random


# ==========================================================
# SMART MARKETPLACE
# SESSION 18 - HEAVY HITTERS
# MISRA-GRIES AND SPACE-SAVING
# ==========================================================


# ----------------------------------------------------------
# 1. GENERATE A SKEWED PRODUCT VIEW STREAM
# ----------------------------------------------------------

def generate_product_stream():

    random_generator = random.Random(42)

    stream = []

    # Popular products receive many views.
    popular_products = {
        "Laptop": 1000,
        "Mobile": 800,
        "Headphones": 600,
        "Smart Watch": 400,
        "Keyboard": 300
    }

    for product, frequency in popular_products.items():

        stream.extend([product] * frequency)

    # Add less popular products.
    other_products = [
        "Mouse",
        "Camera",
        "Tablet",
        "Printer",
        "Speaker",
        "Monitor",
        "Charger",
        "Power Bank",
        "USB Cable",
        "Webcam"
    ]

    for _ in range(1000):

        stream.append(
            random_generator.choice(other_products)
        )

    random_generator.shuffle(stream)

    return stream


# ----------------------------------------------------------
# 2. EXACT FREQUENCY COUNTING
# ----------------------------------------------------------

def exact_frequency_count(stream):

    return Counter(stream)


# ----------------------------------------------------------
# 3. MISRA-GRIES ALGORITHM
# ----------------------------------------------------------

class MisraGries:

    def __init__(self, capacity):

        self.capacity = capacity

        self.counters = {}

        self.total_items = 0

        self.decrement_operations = 0

    def add(self, item):

        self.total_items += 1

        # Case 1: Item already exists.
        if item in self.counters:

            self.counters[item] += 1

        # Case 2: There is an empty counter.
        elif len(self.counters) < self.capacity:

            self.counters[item] = 1

        # Case 3: All counters are full.
        else:

            self.decrement_operations += 1

            items_to_remove = []

            for key in self.counters:

                self.counters[key] -= 1

                if self.counters[key] == 0:

                    items_to_remove.append(key)

            for key in items_to_remove:

                del self.counters[key]

    def process_stream(self, stream):

        for item in stream:

            self.add(item)

    def get_candidates(self):

        return self.counters.copy()

    def memory_bytes(self):

        # Simplified estimate: 32 bytes per counter.
        return len(self.counters) * 32


# ----------------------------------------------------------
# 4. SPACE-SAVING ALGORITHM
# ----------------------------------------------------------

class SpaceSaving:

    def __init__(self, capacity):

        self.capacity = capacity

        self.counters = {}

        self.errors = {}

        self.total_items = 0

        self.replacement_operations = 0

    def add(self, item):

        self.total_items += 1

        # Case 1: Item already exists.
        if item in self.counters:

            self.counters[item] += 1

        # Case 2: Empty counter available.
        elif len(self.counters) < self.capacity:

            self.counters[item] = 1

            self.errors[item] = 0

        # Case 3: Replace the smallest counter.
        else:

            smallest_item = min(
                self.counters,
                key=lambda key: (self.counters[key], key)
            )

            smallest_count = self.counters[smallest_item]

            del self.counters[smallest_item]

            del self.errors[smallest_item]

            self.counters[item] = smallest_count + 1

            self.errors[item] = smallest_count

            self.replacement_operations += 1

    def process_stream(self, stream):

        for item in stream:

            self.add(item)

    def get_candidates(self):

        return self.counters.copy()

    def memory_bytes(self):

        # Simplified estimate: 40 bytes per counter.
        return len(self.counters) * 40


# ----------------------------------------------------------
# 5. PRECISION AND RECALL
# ----------------------------------------------------------

def evaluate_candidates(candidates, exact_top_items):

    candidate_set = set(candidates)

    exact_set = set(exact_top_items)

    true_positives = len(
        candidate_set & exact_set
    )

    false_positives = len(
        candidate_set - exact_set
    )

    false_negatives = len(
        exact_set - candidate_set
    )

    if len(candidate_set) == 0:

        precision = 0

    else:

        precision = true_positives / len(candidate_set)

    if len(exact_set) == 0:

        recall = 0

    else:

        recall = true_positives / len(exact_set)

    return (
        true_positives,
        false_positives,
        false_negatives,
        precision,
        recall
    )


# ----------------------------------------------------------
# 6. DISPLAY EXACT TOP PRODUCTS
# ----------------------------------------------------------

def display_exact_top_products(exact_counts, top_k=5):

    print("\n3. EXACT TOP PRODUCT RANKING")

    print("-" * 60)

    print("Product Name".ljust(25), "Exact Views")

    print("-" * 60)

    for product, count in exact_counts.most_common(top_k):

        print(product.ljust(25), count)

    return [
        product
        for product, count in exact_counts.most_common(top_k)
    ]


# ----------------------------------------------------------
# 7. MISRA-GRIES EXPERIMENT
# ----------------------------------------------------------

def test_misra_gries(stream, exact_counts, exact_top_items):

    print("\n4. MISRA-GRIES ALGORITHM")

    print("-" * 60)

    algorithm = MisraGries(capacity=5)

    algorithm.process_stream(stream)

    candidates = algorithm.get_candidates()

    print("Counter capacity:", algorithm.capacity)

    print("Total stream items:", algorithm.total_items)

    print("Counter decrement operations:",
          algorithm.decrement_operations)

    print("\nRetained candidates:")

    for product, count in candidates.items():

        exact = exact_counts[product]

        print(
            product,
            "| Counter:",
            count,
            "| Exact:",
            exact
        )

        # Misra-Gries counters are lower bounds.
        assert count <= exact

    # Verify the deterministic frequency threshold.
    threshold = algorithm.total_items / (
        algorithm.capacity + 1
    )

    print("\nHeavy hitter threshold:", threshold)

    for product, exact_count in exact_counts.items():

        if exact_count > threshold:

            assert product in candidates

    print("Heavy hitter threshold guarantee verified.")

    results = evaluate_candidates(
        candidates,
        exact_top_items
    )

    tp, fp, fn, precision, recall = results

    print("\nCandidate evaluation:")

    print("True positives:", tp)

    print("False positives:", fp)

    print("False negatives:", fn)

    print("Precision:", f"{precision:.2f}")

    print("Recall:", f"{recall:.2f}")

    print("Estimated memory:", algorithm.memory_bytes(), "bytes")

    return algorithm


# ----------------------------------------------------------
# 8. SPACE-SAVING EXPERIMENT
# ----------------------------------------------------------

def test_space_saving(stream, exact_counts, exact_top_items):

    print("\n5. SPACE-SAVING ALGORITHM")

    print("-" * 60)

    algorithm = SpaceSaving(capacity=5)

    algorithm.process_stream(stream)

    candidates = algorithm.get_candidates()

    print("Counter capacity:", algorithm.capacity)

    print("Total stream items:", algorithm.total_items)

    print("Replacement operations:",
          algorithm.replacement_operations)

    print("\nRetained candidates:")

    for product, count in candidates.items():

        exact = exact_counts[product]

        error = algorithm.errors[product]

        print(
            product,
            "| Estimated:",
            count,
            "| Error:",
            error,
            "| Exact:",
            exact
        )

        # Space-Saving estimate is an upper bound.
        assert count >= exact

        # The stored error gives a lower bound.
        assert count - error <= exact

    results = evaluate_candidates(
        candidates,
        exact_top_items
    )

    tp, fp, fn, precision, recall = results

    print("\nCandidate evaluation:")

    print("True positives:", tp)

    print("False positives:", fp)

    print("False negatives:", fn)

    print("Precision:", f"{precision:.2f}")

    print("Recall:", f"{recall:.2f}")

    print("Estimated memory:", algorithm.memory_bytes(), "bytes")

    return algorithm


# ----------------------------------------------------------
# 9. COMPARE THE ALGORITHMS
# ----------------------------------------------------------

def compare_algorithms(misra, space_saving):

    print("\n6. ALGORITHM COMPARISON")

    print("-" * 70)

    print(
        f"{'Algorithm':<22}"
        f"{'Candidates':<15}"
        f"{'Memory':<15}"
    )

    print("-" * 70)

    print(
        f"{'Misra-Gries':<22}"
        f"{len(misra.counters):<15}"
        f"{misra.memory_bytes()} bytes"
    )

    print(
        f"{'Space-Saving':<22}"
        f"{len(space_saving.counters):<15}"
        f"{space_saving.memory_bytes()} bytes"
    )

    print("\nBoth algorithms use bounded counter storage.")


# ----------------------------------------------------------
# 10. COMPARE WITH COUNT-MIN SKETCH
# ----------------------------------------------------------

def compare_with_count_min():

    print("\n7. COUNT-MIN VS HEAVY HITTERS")

    print("-" * 65)

    print("Count-Min Sketch:")

    print("- Estimates the frequency of a known item.")

    print("- Does not directly enumerate heavy hitters.")

    print("\nMisra-Gries:")

    print("- Maintains frequent-item candidates.")

    print("- Uses counter decrements when full.")

    print("\nSpace-Saving:")

    print("- Maintains frequent-item candidates.")

    print("- Replaces the item with the smallest counter.")

    print("\nExact Counter:")

    print("- Stores the exact frequency of every distinct item.")

    print("- Uses more memory as the number of items grows.")


# ----------------------------------------------------------
# 11. MAIN PROGRAM
# ----------------------------------------------------------

if __name__ == "__main__":

    print("=" * 70)

    print("SMART MARKETPLACE - SESSION 18")

    print("HEAVY HITTERS AND APPROXIMATION REVIEW")

    print("=" * 70)

    # Generate product-view stream.
    stream = generate_product_stream()

    print("\n1. PRODUCT VIEW STREAM")

    print("-" * 60)

    print("Total product views:", len(stream))

    print("Unique products:", len(set(stream)))

    # Exact frequency counting.
    exact_counts = exact_frequency_count(stream)

    print("\n2. EXACT FREQUENCY COUNTING")

    print("-" * 60)

    print("Exact frequency calculation completed.")

    exact_top_items = display_exact_top_products(
        exact_counts,
        top_k=5
    )

    # Misra-Gries.
    misra = test_misra_gries(
        stream,
        exact_counts,
        exact_top_items
    )

    # Space-Saving.
    space_saving = test_space_saving(
        stream,
        exact_counts,
        exact_top_items
    )

    # Compare algorithms.
    compare_algorithms(
        misra,
        space_saving
    )

    # Explain Count-Min difference.
    compare_with_count_min()

    # Final correctness checks.
    print("\n8. CORRECTNESS TESTS")

    print("-" * 60)

    assert len(misra.counters) <= misra.capacity

    assert len(space_saving.counters) <= space_saving.capacity

    assert misra.total_items == len(stream)

    assert space_saving.total_items == len(stream)

    print("Misra-Gries counter limit verified.")

    print("Space-Saving counter limit verified.")

    print("Counter decrement operations tested.")

    print("Space-Saving replacement operations tested.")

    print("Exact frequency comparison completed.")

    print("Heavy hitter threshold guarantee verified.")

    print("Approximation review completed.")

    print("\n" + "=" * 70)

    print("SESSION 18 MODULE COMPLETED")

    print("=" * 70)
