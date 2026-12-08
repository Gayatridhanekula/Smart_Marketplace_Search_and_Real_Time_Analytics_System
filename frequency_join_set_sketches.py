
import hashlib
import random
import math


# ============================================================
# SMART MARKETPLACE
# SESSION 28 - FREQUENCY SUMMARIES, JOINS AND SET OPERATIONS
# ============================================================

random.seed(28)


# ------------------------------------------------------------
# 1. HASH FUNCTION
# ------------------------------------------------------------

def hash_value(value, seed):
    text = str(seed) + "|" + str(value)

    result = hashlib.blake2b(
        text.encode(),
        digest_size=8
    ).digest()

    return int.from_bytes(result, "big")


# ------------------------------------------------------------
# 2. COUNT-MIN SKETCH
# ------------------------------------------------------------

class CountMinSketch:

    def __init__(self, width=200, depth=5):

        self.width = width
        self.depth = depth

        self.table = [
            [0] * width
            for _ in range(depth)
        ]

    def add(self, item, count=1):

        for row in range(self.depth):

            column = hash_value(item, row) % self.width

            self.table[row][column] += count

    def estimate(self, item):

        estimates = []

        for row in range(self.depth):

            column = hash_value(item, row) % self.width

            estimates.append(
                self.table[row][column]
            )

        return min(estimates)


# ------------------------------------------------------------
# 3. GENERATE STREAMING PRODUCT EVENTS
# ------------------------------------------------------------

print("=" * 75)
print("SMART MARKETPLACE - SESSION 28")
print("FREQUENCY SUMMARIES, JOINS AND SET OPERATIONS")
print("=" * 75)

products = [
    "Mobile",
    "Laptop",
    "Headphones",
    "Keyboard",
    "Mouse"
]

events = []

for i in range(5000):

    # Mobile is intentionally more popular.
    if random.random() < 0.40:
        product = "Mobile"
    else:
        product = random.choice(products)

    events.append(product)


# ------------------------------------------------------------
# 4. EXACT FREQUENCY COUNTS
# ------------------------------------------------------------

print("\n1. EXACT FREQUENCY COUNTS")
print("-" * 65)

exact_counts = {}

for product in events:

    exact_counts[product] = (
        exact_counts.get(product, 0) + 1
    )

for product, count in exact_counts.items():

    print(product, ":", count)


# ------------------------------------------------------------
# 5. COUNT-MIN SKETCH FREQUENCY ESTIMATION
# ------------------------------------------------------------

print("\n2. COUNT-MIN SKETCH")
print("-" * 65)

cms = CountMinSketch(width=200, depth=5)

for product in events:
    cms.add(product)

for product in products:

    estimate = cms.estimate(product)
    exact = exact_counts.get(product, 0)

    print(
        product,
        "| Exact:",
        exact,
        "| Estimated:",
        estimate,
        "| Error:",
        estimate - exact
    )


# ------------------------------------------------------------
# 6. HEAVY HITTER DETECTION
# ------------------------------------------------------------

print("\n3. HEAVY HITTER DETECTION")
print("-" * 65)

threshold = 500

print("Heavy hitter threshold:", threshold)

for product in products:

    estimate = cms.estimate(product)

    if estimate >= threshold:

        print(
            "Heavy hitter:",
            product,
            "| Estimated frequency:",
            estimate
        )


# ------------------------------------------------------------
# 7. SPACE-SAVING HEAVY HITTER SUMMARY
# ------------------------------------------------------------

class SpaceSaving:

    def __init__(self, capacity=3):

        self.capacity = capacity
        self.counters = {}

    def add(self, item):

        if item in self.counters:

            self.counters[item] += 1

        elif len(self.counters) < self.capacity:

            self.counters[item] = 1

        else:

            smallest_item = min(
                self.counters,
                key=self.counters.get
            )

            smallest_count = self.counters[smallest_item]

            del self.counters[smallest_item]

            self.counters[item] = smallest_count + 1


summary = SpaceSaving(capacity=3)

for product in events:
    summary.add(product)

print("\n4. SPACE-SAVING SUMMARY")
print("-" * 65)

for product, count in summary.counters.items():

    print(product, ":", count)


# ------------------------------------------------------------
# 8. SKETCH-BASED JOIN ESTIMATION
# ------------------------------------------------------------

print("\n5. SKETCH-BASED JOIN ESTIMATION")
print("-" * 65)

# Two frequency tables represent two marketplace datasets.
# The join size is the sum of:
# frequency_A[item] * frequency_B[item]
#
# We estimate this using Count-Min Sketch estimates.
# This is an approximation, not an exact join result.

dataset_A = {
    "Mobile": 100,
    "Laptop": 50,
    "Mouse": 80,
    "Keyboard": 30
}

dataset_B = {
    "Mobile": 40,
    "Laptop": 20,
    "Mouse": 60,
    "Headphones": 25
}

sketch_A = CountMinSketch(width=200, depth=5)
sketch_B = CountMinSketch(width=200, depth=5)

for item, count in dataset_A.items():
    sketch_A.add(item, count)

for item, count in dataset_B.items():
    sketch_B.add(item, count)

estimated_join = 0

for item in set(dataset_A) | set(dataset_B):

    estimated_join += (
        sketch_A.estimate(item) *
        sketch_B.estimate(item)
    )

exact_join = sum(
    dataset_A.get(item, 0) *
    dataset_B.get(item, 0)
    for item in set(dataset_A) | set(dataset_B)
)

print("Exact join result:", exact_join)
print("Sketch estimated join:", estimated_join)

print(
    "Join estimation error:",
    estimated_join - exact_join
)

print(
    "Note: This calculation assumes both sketches use "
    "the same item keys and compatible hash functions."
)


# ------------------------------------------------------------
# 9. MINHASH JACCARD SIMILARITY
# ------------------------------------------------------------

print("\n6. MINHASH JACCARD SIMILARITY")
print("-" * 65)


class MinHash:

    def __init__(self, num_hashes=100):

        self.num_hashes = num_hashes

    def signature(self, values):

        signature = []

        for seed in range(self.num_hashes):

            minimum = min(
                hash_value(value, seed)
                for value in values
            )

            signature.append(minimum)

        return signature

    def similarity(self, signature_A, signature_B):

        matches = 0

        for a, b in zip(signature_A, signature_B):

            if a == b:
                matches += 1

        return matches / len(signature_A)


products_A = {
    "Mobile",
    "Laptop",
    "Mouse",
    "Keyboard",
    "Tablet"
}

products_B = {
    "Mobile",
    "Laptop",
    "Mouse",
    "Headphones",
    "Camera"
}

minhash = MinHash(num_hashes=100)

signature_A = minhash.signature(products_A)
signature_B = minhash.signature(products_B)

estimated_similarity = minhash.similarity(
    signature_A,
    signature_B
)

intersection = products_A & products_B
union = products_A | products_B

exact_similarity = len(intersection) / len(union)

print("Exact intersection size:", len(intersection))
print("Exact union size:", len(union))

print(
    "Exact Jaccard similarity:",
    round(exact_similarity, 4)
)

print(
    "MinHash estimated similarity:",
    round(estimated_similarity, 4)
)


# ------------------------------------------------------------
# 10. SET UNION AND INTERSECTION
# ------------------------------------------------------------

print("\n7. SET OPERATIONS")
print("-" * 65)

print("Set A:", products_A)
print("Set B:", products_B)

print("Union:", products_A | products_B)
print("Intersection:", products_A & products_B)

print("Only in A:", products_A - products_B)
print("Only in B:", products_B - products_A)


# ------------------------------------------------------------
# 11. CORRECTNESS TESTS
# ------------------------------------------------------------

print("\n8. CORRECTNESS TESTS")
print("-" * 65)

# Test 1: Count-Min Sketch should not underestimate
# when updates are nonnegative.

test_sketch = CountMinSketch(width=500, depth=5)

test_values = [
    "Mobile",
    "Mobile",
    "Laptop",
    "Mobile",
    "Mouse"
]

test_exact = {}

for item in test_values:

    test_sketch.add(item)

    test_exact[item] = test_exact.get(item, 0) + 1

for item, exact in test_exact.items():

    assert test_sketch.estimate(item) >= exact

print("Count-Min Sketch non-underestimation test passed.")


# Test 2: Exact join calculation.

small_A = {
    "A": 3,
    "B": 2
}

small_B = {
    "A": 4,
    "B": 5
}

small_join = sum(
    small_A.get(item, 0) * small_B.get(item, 0)
    for item in set(small_A) | set(small_B)
)

assert small_join == 22

print("Exact small join test passed.")


# Test 3: MinHash signature length.

assert len(signature_A) == 100
assert len(signature_B) == 100

print("MinHash signature test passed.")


# Test 4: Jaccard similarity.

assert 0 <= exact_similarity <= 1

print("Jaccard similarity range test passed.")


# Test 5: Set operations.

assert len(intersection) == 3
assert len(union) == 7

print("Set union and intersection tests passed.")


# Test 6: Space-Saving capacity.

assert len(summary.counters) <= 3

print("Space-Saving memory capacity test passed.")


# ------------------------------------------------------------
# 12. IMPORTANT LIMITATIONS
# ------------------------------------------------------------

print("\n9. IMPORTANT LIMITATIONS")
print("-" * 65)

print("Count-Min Sketch can overestimate frequencies.")
print("Space-Saving keeps a bounded number of candidate items.")
print("MinHash estimates Jaccard similarity using signatures.")
print("Join estimates depend on compatible item hashing.")
print("Exact set operations provide the ground truth.")
print("HLL registers are not subtracted to estimate intersections.")


# ------------------------------------------------------------
# 13. SESSION COMPLETION
# ------------------------------------------------------------

print("\n" + "=" * 75)
print("SESSION 28 MODULE COMPLETED")
print("=" * 75)
