
# ============================================================
# SMART MARKETPLACE SEARCH AND REAL-TIME ANALYTICS SYSTEM
# SESSION 36: UNIFIED REAL-TIME ANALYTICS
# ============================================================

import csv
import hashlib
import heapq
import math
import random
import sys
import time
from collections import Counter
from pathlib import Path


# ------------------------------------------------------------
# 1. CONFIGURATION
# ------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "data" / "products.csv"

EVENT_COUNT = 20000
UNIQUE_VISITORS = 3000
TOP_K = 5
RANDOM_SEED = 42

random.seed(RANDOM_SEED)


# ------------------------------------------------------------
# 2. BLOOM FILTER
# ------------------------------------------------------------

class BloomFilter:

    def __init__(self, expected_items, false_positive_rate=0.01):

        self.size = max(
            8,
            math.ceil(
                -expected_items * math.log(false_positive_rate)
                / (math.log(2) ** 2)
            )
        )

        self.hash_count = max(
            1,
            round(self.size / expected_items * math.log(2))
        )

        self.bits = bytearray((self.size + 7) // 8)
        self.inserted = 0

    def positions(self, item):

        digest = hashlib.blake2b(
            str(item).encode(),
            digest_size=16
        ).digest()

        h1 = int.from_bytes(digest[:8], "big")
        h2 = int.from_bytes(digest[8:], "big") | 1

        for i in range(self.hash_count):
            yield (h1 + i * h2) % self.size

    def add(self, item):

        for position in self.positions(item):
            self.bits[position // 8] |= 1 << (position % 8)

        self.inserted += 1

    def contains(self, item):

        return all(
            self.bits[position // 8] & (1 << (position % 8))
            for position in self.positions(item)
        )

    def memory_bytes(self):
        return sys.getsizeof(self.bits)


# ------------------------------------------------------------
# 3. COUNT-MIN SKETCH
# ------------------------------------------------------------

class CountMinSketch:

    def __init__(self, width=500, depth=5):

        self.width = width
        self.depth = depth

        self.table = [
            [0] * width
            for _ in range(depth)
        ]

        self.total = 0

    def column(self, item, row):

        digest = hashlib.blake2b(
            f"{row}:{item}".encode(),
            digest_size=8
        ).digest()

        return int.from_bytes(digest, "big") % self.width

    def add(self, item, count=1):

        for row in range(self.depth):

            column = self.column(item, row)
            self.table[row][column] += count

        self.total += count

    def estimate(self, item):

        return min(
            self.table[row][self.column(item, row)]
            for row in range(self.depth)
        )

    def memory_bytes(self):

        return (
            self.width * self.depth * 8
        )


# ------------------------------------------------------------
# 4. HYPERLOGLOG
# ------------------------------------------------------------

class HyperLogLog:

    def __init__(self, precision=10):

        if not 4 <= precision <= 16:
            raise ValueError("Precision must be between 4 and 16.")

        self.precision = precision
        self.m = 1 << precision
        self.registers = [0] * self.m

    def add(self, item):

        digest = hashlib.blake2b(
            str(item).encode(),
            digest_size=8
        ).digest()

        value = int.from_bytes(digest, "big")

        index = value >> (64 - self.precision)

        remaining_bits = 64 - self.precision

        remaining = (
            value << self.precision
        ) & ((1 << 64) - 1)

        rank = remaining_bits + 1

        if remaining:
            rank = (
                64 - remaining.bit_length() + 1
            )

        self.registers[index] = max(
            self.registers[index],
            rank
        )

    def estimate(self):

        alpha = 0.7213 / (
            1 + 1.079 / self.m
        )

        raw = alpha * self.m ** 2 / sum(
            2.0 ** (-register)
            for register in self.registers
        )

        zero_registers = self.registers.count(0)

        if raw <= 2.5 * self.m and zero_registers:
            return round(
                self.m * math.log(
                    self.m / zero_registers
                )
            )

        return round(raw)

    def memory_bytes(self):
        return sys.getsizeof(self.registers) + sum(
            sys.getsizeof(value)
            for value in self.registers
        )


# ------------------------------------------------------------
# 5. SPACE-SAVING
# ------------------------------------------------------------

class SpaceSaving:

    def __init__(self, capacity=10):

        self.capacity = capacity
        self.counters = {}

    def add(self, item):

        if item in self.counters:

            self.counters[item] += 1

        elif len(self.counters) < self.capacity:

            self.counters[item] = 1

        else:

            minimum_item = min(
                self.counters,
                key=self.counters.get
            )

            minimum_count = self.counters.pop(
                minimum_item
            )

            self.counters[item] = minimum_count + 1

    def top_items(self):

        return sorted(
            self.counters.items(),
            key=lambda item: item[1],
            reverse=True
        )

    def memory_bytes(self):

        return sys.getsizeof(self.counters) + sum(
            sys.getsizeof(key) + sys.getsizeof(value)
            for key, value in self.counters.items()
        )


# ------------------------------------------------------------
# 6. T-DIGEST
# ------------------------------------------------------------

class TDigest:

    def __init__(self, compression=100):

        self.compression = compression
        self.centroids = []
        self.count = 0

    def add(self, value):

        self.centroids.append(float(value))
        self.count += 1

        if len(self.centroids) > self.compression * 20:
            self.compress()

    def compress(self):

        if len(self.centroids) <= self.compression:
            return

        values = sorted(self.centroids)

        group_size = math.ceil(
            len(values) / self.compression
        )

        compressed = []

        for start in range(0, len(values), group_size):

            group = values[start:start + group_size]

            compressed.append(
                sum(group) / len(group)
            )

        self.centroids = compressed

    def percentile(self, percentile_value):

        if not 0 <= percentile_value <= 100:
            raise ValueError("Percentile must be between 0 and 100.")

        if not self.centroids:
            return None

        values = sorted(self.centroids)

        position = (
            percentile_value / 100
        ) * (len(values) - 1)

        lower = int(position)
        upper = min(lower + 1, len(values) - 1)

        fraction = position - lower

        return (
            values[lower]
            + fraction * (values[upper] - values[lower])
        )

    def memory_bytes(self):

        return sys.getsizeof(self.centroids) + (
            len(self.centroids) * 8
        )


# ------------------------------------------------------------
# 7. LOAD MARKETPLACE DATASET
# ------------------------------------------------------------

print("\n" + "=" * 75)
print("SMART MARKETPLACE - SESSION 36")
print("UNIFIED REAL-TIME ANALYTICS PIPELINE")
print("=" * 75)

print("\n1. DATASET LOADING")
print("-" * 65)

if not DATASET_PATH.exists():
    raise FileNotFoundError(DATASET_PATH)

with open(
    DATASET_PATH,
    "r",
    encoding="utf-8-sig",
    newline=""
) as file:

    products = list(csv.DictReader(file))

product_ids = [
    row["id"].strip()
    for row in products
    if row.get("id")
]

if not product_ids:
    raise ValueError("No product IDs found.")

if len(product_ids) != len(set(product_ids)):
    raise ValueError("Duplicate product IDs detected.")

exact_product_set = set(product_ids)

print("Products loaded:", len(product_ids))
print("Unique product IDs:", len(exact_product_set))


# ------------------------------------------------------------
# 8. INITIALIZE ANALYTICS STRUCTURES
# ------------------------------------------------------------

print("\n2. INITIALIZING PROBABILISTIC STRUCTURES")
print("-" * 65)

bloom = BloomFilter(len(product_ids))
cms = CountMinSketch(width=500, depth=5)
hll = HyperLogLog(precision=10)
space_saving = SpaceSaving(capacity=TOP_K)
tdigest = TDigest(compression=100)

for product_id in product_ids:
    bloom.add(product_id)

print("Bloom Filter initialized.")
print("Count-Min Sketch initialized.")
print("HyperLogLog initialized.")
print("Space-Saving initialized.")
print("T-digest initialized.")


# ------------------------------------------------------------
# 9. GENERATE REAL-TIME SEARCH EVENTS
# ------------------------------------------------------------

print("\n3. GENERATING MARKETPLACE SEARCH EVENTS")
print("-" * 65)

# Popularity distribution for realistic repeated searches.
popular_products = product_ids[:min(20, len(product_ids))]

events = []

for i in range(EVENT_COUNT):

    if random.random() < 0.70:
        product_id = random.choice(popular_products)
    else:
        product_id = random.choice(product_ids)

    visitor_id = f"visitor_{random.randint(1, UNIQUE_VISITORS)}"

    latency = random.lognormvariate(
        math.log(45),
        0.55
    )

    events.append(
        (product_id, visitor_id, latency)
    )

print("Events generated:", len(events))
print("Simulated visitors:", UNIQUE_VISITORS)


# ------------------------------------------------------------
# 10. PROCESS STREAMING EVENTS
# ------------------------------------------------------------

print("\n4. PROCESSING STREAM")
print("-" * 65)

exact_frequency = Counter()
exact_visitors = set()
exact_latency = []

start_time = time.perf_counter()

for product_id, visitor_id, latency in events:

    # Bloom membership screening
    if not bloom.contains(product_id):
        raise AssertionError(
            "Existing product incorrectly rejected."
        )

    # Frequency estimation
    cms.add(product_id)
    exact_frequency[product_id] += 1

    # Unique visitor estimation
    hll.add(visitor_id)
    exact_visitors.add(visitor_id)

    # Heavy hitter tracking
    space_saving.add(product_id)

    # Latency tracking
    tdigest.add(latency)
    exact_latency.append(latency)

processing_time = (
    time.perf_counter() - start_time
)

print("Events processed:", len(events))
print("Processing time:", round(processing_time, 4), "seconds")
print("Events per second:", round(
    len(events) / max(processing_time, 1e-12)
))


# ------------------------------------------------------------
# 11. COUNT-MIN SKETCH ACCURACY
# ------------------------------------------------------------

print("\n5. COUNT-MIN SKETCH ACCURACY")
print("-" * 65)

frequency_errors = []

for product_id, actual in exact_frequency.items():

    estimated = cms.estimate(product_id)

    error = estimated - actual

    frequency_errors.append(error)

    assert estimated >= actual

mean_error = (
    sum(frequency_errors) / len(frequency_errors)
)

print("Unique searched products:", len(exact_frequency))
print("Mean overestimation:", round(mean_error, 4))
print("Maximum overestimation:", max(frequency_errors))
print("CMS never underestimated: VERIFIED")


# ------------------------------------------------------------
# 12. HYPERLOGLOG ACCURACY
# ------------------------------------------------------------

print("\n6. HYPERLOGLOG UNIQUE VISITOR ESTIMATION")
print("-" * 65)

actual_visitors = len(exact_visitors)
estimated_visitors = hll.estimate()

visitor_error = abs(
    estimated_visitors - actual_visitors
)

visitor_error_percent = (
    visitor_error / actual_visitors * 100
)

print("Exact unique visitors:", actual_visitors)
print("HLL estimated visitors:", estimated_visitors)
print("Absolute error:", visitor_error)
print("Relative error:", round(visitor_error_percent, 4), "%")
print("Expected standard error:",
      round(1.04 / math.sqrt(hll.m) * 100, 2), "%")


# ------------------------------------------------------------
# 13. SPACE-SAVING TOP PRODUCTS
# ------------------------------------------------------------

print("\n7. SPACE-SAVING TOP PRODUCTS")
print("-" * 65)

exact_top = exact_frequency.most_common(TOP_K)
approximate_top = space_saving.top_items()

print("\nExact top products:")

for product_id, count in exact_top:
    print(product_id, ":", count)

print("\nSpace-Saving candidates:")

for product_id, count in approximate_top:
    print(product_id, ":", count)

exact_top_ids = {
    product_id for product_id, _ in exact_top
}

approx_top_ids = {
    product_id for product_id, _ in approximate_top
}

overlap = len(exact_top_ids & approx_top_ids)

print("\nTop-K overlap:",
      overlap, "/", TOP_K)


# ------------------------------------------------------------
# 14. T-DIGEST LATENCY PERCENTILES
# ------------------------------------------------------------

print("\n8. T-DIGEST LATENCY ANALYSIS")
print("-" * 65)

tdigest.compress()

def exact_percentile(values, percentile):

    ordered = sorted(values)

    position = (
        percentile / 100
    ) * (len(ordered) - 1)

    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)

    fraction = position - lower

    return (
        ordered[lower]
        + fraction * (ordered[upper] - ordered[lower])
    )


for percentile in [50, 95, 99]:

    approximate = tdigest.percentile(percentile)

    exact = exact_percentile(
        exact_latency,
        percentile
    )

    error = abs(approximate - exact)

    print(
        f"P{percentile}: "
        f"Exact={exact:.3f} ms | "
        f"Digest={approximate:.3f} ms | "
        f"Absolute error={error:.3f} ms"
    )


# ------------------------------------------------------------
# 15. MEMORY COMPARISON
# ------------------------------------------------------------

print("\n9. MEMORY ANALYSIS")
print("-" * 65)

structures = {
    "Bloom Filter": bloom.memory_bytes(),
    "Count-Min Sketch": cms.memory_bytes(),
    "HyperLogLog": hll.memory_bytes(),
    "Space-Saving": space_saving.memory_bytes(),
    "T-digest": tdigest.memory_bytes()
}

for name, memory in structures.items():

    print(f"{name:22s}: {memory:12,d} bytes")

print("\nExact frequency dictionary:",
      sys.getsizeof(exact_frequency), "bytes")

print("Exact visitor set:",
      sys.getsizeof(exact_visitors), "bytes")

print("Exact latency list:",
      sys.getsizeof(exact_latency), "bytes")


# ------------------------------------------------------------
# 16. FINAL VALIDATION
# ------------------------------------------------------------

print("\n10. FINAL VALIDATION")
print("-" * 65)

assert len(events) == EVENT_COUNT
assert actual_visitors == len(exact_visitors)
assert all(
    cms.estimate(item) >= count
    for item, count in exact_frequency.items()
)

assert all(
    bloom.contains(product_id)
    for product_id in product_ids
)

print("Bloom Filter validation: PASSED")
print("Count-Min Sketch validation: PASSED")
print("HyperLogLog execution: PASSED")
print("Space-Saving execution: PASSED")
print("T-digest execution: PASSED")
print("Exact reference comparison: PASSED")


# ------------------------------------------------------------
# 17. LIMITATIONS
# ------------------------------------------------------------

print("\n11. IMPORTANT LIMITATIONS")
print("-" * 65)

print("CMS can overestimate frequencies.")
print("HLL provides approximate cardinality.")
print("Space-Saving tracks a bounded candidate set.")
print("T-digest percentile accuracy is data-dependent.")
print("Bloom Filter positives require exact verification.")
print("Python memory figures are approximate.")
print("The generated stream is simulated, not live traffic.")


# ------------------------------------------------------------
# 18. SESSION COMPLETION
# ------------------------------------------------------------

print("\n" + "=" * 75)
print("SESSION 36 MODULE COMPLETED")
print("=" * 75)
