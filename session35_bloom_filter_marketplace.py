
# ============================================================
# SMART MARKETPLACE SEARCH AND REAL-TIME ANALYTICS SYSTEM
# SESSION 35: BLOOM FILTER MARKETPLACE INTEGRATION
# ============================================================

import csv
import hashlib
import math
import sys
import time
from pathlib import Path


# ------------------------------------------------------------
# 1. PROJECT CONFIGURATION
# ------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "data" / "products.csv"

TARGET_FALSE_POSITIVE_RATE = 0.01
TEST_ABSENT_PRODUCTS = 5000


# ------------------------------------------------------------
# 2. BLOOM FILTER IMPLEMENTATION
# ------------------------------------------------------------

class BloomFilter:

    def __init__(self, expected_items, false_positive_rate=0.01):

        if expected_items <= 0:
            raise ValueError("Expected items must be positive.")

        if not 0 < false_positive_rate < 1:
            raise ValueError("False-positive rate must be between 0 and 1.")

        self.expected_items = expected_items
        self.false_positive_rate = false_positive_rate

        # Optimal bit-array size
        self.size = math.ceil(
            -expected_items * math.log(false_positive_rate)
            / (math.log(2) ** 2)
        )

        # Optimal number of hash functions
        self.hash_count = max(
            1,
            round((self.size / expected_items) * math.log(2))
        )

        self.bit_array = bytearray((self.size + 7) // 8)

        self.inserted_items = 0

    def _hashes(self, item):

        item = str(item).encode("utf-8")

        digest = hashlib.blake2b(
            item,
            digest_size=16
        ).digest()

        hash1 = int.from_bytes(digest[:8], "big")
        hash2 = int.from_bytes(digest[8:], "big") | 1

        for i in range(self.hash_count):

            yield (
                hash1 + i * hash2
            ) % self.size

    def add(self, item):

        for position in self._hashes(item):

            byte_index = position // 8
            bit_index = position % 8

            self.bit_array[byte_index] |= (
                1 << bit_index
            )

        self.inserted_items += 1

    def contains(self, item):

        for position in self._hashes(item):

            byte_index = position // 8
            bit_index = position % 8

            if not (
                self.bit_array[byte_index]
                & (1 << bit_index)
            ):
                return False

        return True

    def theoretical_false_positive_rate(self):

        return (
            1 - math.exp(
                -self.hash_count
                * self.inserted_items
                / self.size
            )
        ) ** self.hash_count

    def memory_bytes(self):

        return sys.getsizeof(self.bit_array)


# ------------------------------------------------------------
# 3. LOAD ACTUAL MARKETPLACE DATASET
# ------------------------------------------------------------

print("\n" + "=" * 75)
print("SMART MARKETPLACE - SESSION 35")
print("BLOOM FILTER PRODUCT MEMBERSHIP INTEGRATION")
print("=" * 75)

print("\n1. LOADING MARKETPLACE DATASET")
print("-" * 65)

if not DATASET_PATH.exists():

    raise FileNotFoundError(
        f"Dataset not found: {DATASET_PATH}"
    )

with open(
    DATASET_PATH,
    "r",
    encoding="utf-8-sig",
    newline=""
) as file:

    reader = csv.DictReader(file)

    if not reader.fieldnames or "id" not in reader.fieldnames:
        raise ValueError("Dataset must contain an 'id' column.")

    product_ids = [
        row["id"].strip()
        for row in reader
        if row.get("id") and row["id"].strip()
    ]

if not product_ids:
    raise ValueError("No product IDs found in dataset.")

if len(product_ids) != len(set(product_ids)):
    raise ValueError("Duplicate product IDs found.")

exact_products = set(product_ids)

print("Dataset:", DATASET_PATH.name)
print("Total products:", len(product_ids))
print("Unique product IDs:", len(exact_products))


# ------------------------------------------------------------
# 4. CREATE BLOOM FILTER
# ------------------------------------------------------------

print("\n2. BLOOM FILTER CONSTRUCTION")
print("-" * 65)

bloom = BloomFilter(
    expected_items=len(product_ids),
    false_positive_rate=TARGET_FALSE_POSITIVE_RATE
)

start_time = time.perf_counter()

for product_id in product_ids:
    bloom.add(product_id)

construction_time = (
    time.perf_counter() - start_time
) * 1000

print("Expected items:", bloom.expected_items)
print("Bit-array size:", bloom.size, "bits")
print("Hash functions:", bloom.hash_count)
print("Inserted items:", bloom.inserted_items)
print("Construction time:", round(construction_time, 4), "ms")


# ------------------------------------------------------------
# 5. FALSE NEGATIVE TEST
# ------------------------------------------------------------

print("\n3. FALSE NEGATIVE VERIFICATION")
print("-" * 65)

false_negatives = []

for product_id in product_ids:

    if not bloom.contains(product_id):
        false_negatives.append(product_id)

print("Existing products tested:", len(product_ids))
print("False negatives:", len(false_negatives))

if false_negatives:
    raise AssertionError("Bloom Filter produced false negatives.")

print("Verification: PASSED")


# ------------------------------------------------------------
# 6. FALSE POSITIVE EXPERIMENT
# ------------------------------------------------------------

print("\n4. FALSE POSITIVE EXPERIMENT")
print("-" * 65)

absent_products = [
    f"NON_EXISTENT_PRODUCT_{i}"
    for i in range(TEST_ABSENT_PRODUCTS)
]

false_positives = 0

start_time = time.perf_counter()

for product_id in absent_products:

    if bloom.contains(product_id):
        false_positives += 1

query_time = (
    time.perf_counter() - start_time
) * 1000

empirical_fpr = (
    false_positives / TEST_ABSENT_PRODUCTS
)

theoretical_fpr = (
    bloom.theoretical_false_positive_rate()
)

print("Absent products tested:", TEST_ABSENT_PRODUCTS)
print("False positives:", false_positives)
print("Empirical false-positive rate:",
      round(empirical_fpr * 100, 4), "%")

print("Theoretical false-positive rate:",
      round(theoretical_fpr * 100, 4), "%")

print("Absent-product query time:",
      round(query_time, 4), "ms")


# ------------------------------------------------------------
# 7. EXACT SET VS BLOOM FILTER MEMORY
# ------------------------------------------------------------

print("\n5. MEMORY COMPARISON")
print("-" * 65)

bloom_memory = bloom.memory_bytes()

exact_set_memory = (
    sys.getsizeof(exact_products)
    + sum(
        sys.getsizeof(item)
        for item in exact_products
    )
)

print("Bloom Filter memory:",
      bloom_memory, "bytes")

print("Exact Python set memory:",
      exact_set_memory, "bytes")

print("Bloom Filter bits per product:",
      round(bloom.size / len(product_ids), 2))

if bloom_memory > 0:

    print("Approximate memory reduction:",
          round(
              (1 - bloom_memory / exact_set_memory) * 100,
              2
          ),
          "%")


# ------------------------------------------------------------
# 8. MARKETPLACE LOOKUP SIMULATION
# ------------------------------------------------------------

print("\n6. MARKETPLACE DATABASE LOOKUP SIMULATION")
print("-" * 65)

queries = product_ids + absent_products

database_lookups = 0
bloom_negative = 0
successful_searches = 0
unnecessary_lookups = 0

start_time = time.perf_counter()

for product_id in queries:

    # Bloom Filter negative:
    # Product definitely does not exist.
    if not bloom.contains(product_id):

        bloom_negative += 1
        continue

    # Bloom Filter positive:
    # Perform exact database/set verification.
    database_lookups += 1

    if product_id in exact_products:
        successful_searches += 1
    else:
        unnecessary_lookups += 1

simulation_time = (
    time.perf_counter() - start_time
) * 1000

print("Total queries:", len(queries))
print("Bloom negative results:", bloom_negative)
print("Exact lookups performed:", database_lookups)
print("Successful product searches:", successful_searches)
print("False-positive database lookups:", unnecessary_lookups)

print("Total simulation time:",
      round(simulation_time, 4), "ms")

print("Exact lookup reduction:",
      round(
          (1 - database_lookups / len(queries)) * 100,
          2
      ),
      "%")


# ------------------------------------------------------------
# 9. EXACT GROUND TRUTH VERIFICATION
# ------------------------------------------------------------

print("\n7. EXACT REFERENCE COMPARISON")
print("-" * 65)

for product_id in product_ids:

    assert product_id in exact_products
    assert bloom.contains(product_id)

for product_id in absent_products:

    if not bloom.contains(product_id):
        assert product_id not in exact_products

print("Exact reference comparison completed.")
print("All existing products correctly recognized.")
print("All Bloom negatives verified against exact set.")
print("False positives correctly handled using exact lookup.")


# ------------------------------------------------------------
# 10. IMPORTANT LIMITATIONS
# ------------------------------------------------------------

print("\n8. IMPORTANT LIMITATIONS")
print("-" * 65)

print("Bloom Filters can produce false positives.")
print("Bloom Filters do not produce false negatives")
print("when implemented and populated correctly.")
print("A positive result must be verified using exact storage.")
print("A negative result can safely skip the exact lookup.")
print("False-positive probability increases as the filter fills.")
print("Bloom Filters do not store complete product information.")
print("They cannot directly return matching product records.")


# ------------------------------------------------------------
# 11. SESSION COMPLETION
# ------------------------------------------------------------

print("\n" + "=" * 75)
print("SESSION 35 MODULE COMPLETED")
print("=" * 75)
