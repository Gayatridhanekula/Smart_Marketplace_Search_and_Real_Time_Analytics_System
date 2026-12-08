
import hashlib
import random
import time
from collections import deque, Counter


# ============================================================
# SMART MARKETPLACE
# SESSION 30 - REAL-TIME PIPELINE INTEGRATION
# ============================================================

random.seed(30)


# ------------------------------------------------------------
# 1. HASH FUNCTION
# ------------------------------------------------------------

def hash_value(value, seed):

    data = f"{seed}|{value}".encode()

    result = hashlib.blake2b(
        data,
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

    def add(self, item):

        for row in range(self.depth):

            column = hash_value(item, row) % self.width

            self.table[row][column] += 1

    def estimate(self, item):

        return min(
            self.table[row][
                hash_value(item, row) % self.width
            ]
            for row in range(self.depth)
        )


# ------------------------------------------------------------
# 3. HYPERLOGLOG
# ------------------------------------------------------------

class HyperLogLog:

    def __init__(self, precision=8):

        self.precision = precision
        self.m = 1 << precision

        self.registers = [0] * self.m

    def add(self, item):

        hashed = hash_value(item, 100)

        index = hashed >> (64 - self.precision)

        remaining = (
            hashed << self.precision
        ) & ((1 << 64) - 1)

        binary = format(
            remaining,
            "064b"
        )

        rank = len(binary) - len(binary.lstrip("0")) + 1

        rank = min(
            rank,
            64 - self.precision + 1
        )

        self.registers[index] = max(
            self.registers[index],
            rank
        )

    def estimate(self):

        alpha = 0.7213 / (
            1 + 1.079 / self.m
        )

        estimate = alpha * self.m ** 2 / sum(
            2.0 ** (-value)
            for value in self.registers
        )

        zero_registers = self.registers.count(0)

        if estimate <= 2.5 * self.m and zero_registers:

            estimate = self.m * math_log(
                self.m / zero_registers
            )

        return round(estimate)


def math_log(value):
    import math
    return math.log(value)


# ------------------------------------------------------------
# 4. EVENT GENERATOR
# ------------------------------------------------------------

print("=" * 75)
print("SMART MARKETPLACE - SESSION 30")
print("REAL-TIME PIPELINE INTEGRATION")
print("=" * 75)

products = [
    "Mobile",
    "Laptop",
    "Mouse",
    "Keyboard",
    "Headphones"
]


def generate_event(event_id, timestamp):

    return {
        "event_id": event_id,
        "visitor_id": random.randint(1, 2000),
        "product": random.choice(products),
        "timestamp": timestamp
    }


# ------------------------------------------------------------
# 5. GENERATE NORMAL, BURST AND DRIFT EVENTS
# ------------------------------------------------------------

events = []

# Normal traffic.
for i in range(500):

    events.append(
        generate_event(i, i)
    )

# Burst traffic.
for i in range(500, 800):

    events.append(
        generate_event(i, i)
    )

# Demand shift: Laptop becomes more popular.
for i in range(800, 1200):

    event = generate_event(i, i)

    if random.random() < 0.80:
        event["product"] = "Laptop"

    events.append(event)


# ------------------------------------------------------------
# 6. ADD DUPLICATES AND DELAYED EVENTS
# ------------------------------------------------------------

# Add duplicate copies of selected events.
for index in [10, 50, 100, 200, 300]:

    duplicate = events[index].copy()

    events.append(duplicate)

# Add delayed events with earlier event timestamps.
delayed_events = [
    generate_event(1200 + i, 100 + i)
    for i in range(10)
]

events.extend(delayed_events)

print("\n1. EVENT STREAM")
print("-" * 65)

print("Original generated events:", 1200)
print("Duplicate events added:", 5)
print("Delayed events added:", 10)
print("Total incoming events:", len(events))


# ------------------------------------------------------------
# 7. PIPELINE STATE
# ------------------------------------------------------------

cms = CountMinSketch()
hll = HyperLogLog(precision=8)

window_size = 100

window = deque()
window_counts = Counter()

seen_event_ids = set()

exact_product_counts = Counter()
exact_visitors = set()

duplicates = 0
late_events = 0
processed_events = 0

# Policy:
# Duplicate IDs are discarded.
# Events older than the current event-time watermark
# are counted as late and excluded from window analytics.
watermark = -1


# ------------------------------------------------------------
# 8. PROCESS STREAM
# ------------------------------------------------------------

print("\n2. PROCESSING EVENT STREAM")
print("-" * 65)

start_time = time.perf_counter()

for event in events:

    event_id = event["event_id"]

    # Duplicate handling.
    if event_id in seen_event_ids:

        duplicates += 1
        continue

    seen_event_ids.add(event_id)

    event_time = event["timestamp"]

    # Delayed event policy.
    if event_time < watermark:

        late_events += 1
        continue

    watermark = event_time

    product = event["product"]
    visitor = event["visitor_id"]

    # Process accepted event.
    processed_events += 1

    cms.add(product)
    hll.add(visitor)

    exact_product_counts[product] += 1
    exact_visitors.add(visitor)

    # Sliding window.
    window.append((event_time, product))

    window_counts[product] += 1

    while len(window) > window_size:

        old_time, old_product = window.popleft()

        window_counts[old_product] -= 1

        if window_counts[old_product] == 0:

            del window_counts[old_product]


elapsed = time.perf_counter() - start_time


# ------------------------------------------------------------
# 9. STREAMING ANALYTICS RESULTS
# ------------------------------------------------------------

print("\n3. STREAMING ANALYTICS RESULTS")
print("-" * 65)

print("Accepted events:", processed_events)
print("Duplicate events rejected:", duplicates)
print("Late events rejected:", late_events)

print("\nProduct frequencies:")

for product in products:

    print(
        product,
        "| CMS:",
        cms.estimate(product),
        "| Exact:",
        exact_product_counts[product]
    )

print("\nDistinct visitors:")

print(
    "HyperLogLog estimate:",
    hll.estimate()
)

print(
    "Exact distinct visitors:",
    len(exact_visitors)
)


# ------------------------------------------------------------
# 10. SLIDING WINDOW RESULTS
# ------------------------------------------------------------

print("\n4. SLIDING WINDOW")
print("-" * 65)

print("Window capacity:", window_size)
print("Events retained:", len(window))

print("Recent product frequencies:")

for product, count in window_counts.most_common():

    print(product, ":", count)


# ------------------------------------------------------------
# 11. EXACT REFERENCE CHECK
# ------------------------------------------------------------

print("\n5. EXACT REFERENCE CHECK")
print("-" * 65)

print("Exact accepted event count:", processed_events)

print(
    "Exact product total:",
    sum(exact_product_counts.values())
)

print(
    "Exact visitor count:",
    len(exact_visitors)
)

assert sum(exact_product_counts.values()) == processed_events

print("Exact product event accounting verified.")


# ------------------------------------------------------------
# 12. THROUGHPUT AND STATE REPORT
# ------------------------------------------------------------

print("\n6. PERFORMANCE REPORT")
print("-" * 65)

if elapsed > 0:

    throughput = processed_events / elapsed

else:

    throughput = 0

print("Processing time:", round(elapsed, 6), "seconds")

print(
    "Throughput:",
    round(throughput, 2),
    "events/second"
)

print(
    "CMS counter cells:",
    cms.width * cms.depth
)

print(
    "HLL registers:",
    hll.m
)

print(
    "Window retained events:",
    len(window)
)

print(
    "Duplicate ID tracking entries:",
    len(seen_event_ids)
)

print(
    "Note: Duplicate ID tracking grows with the number of "
    "unique event IDs. The analytics sketches and window "
    "have bounded sizes, but this exact deduplication set "
    "is not bounded."
)


# ------------------------------------------------------------
# 13. CORRECTNESS TESTS
# ------------------------------------------------------------

print("\n7. CORRECTNESS TESTS")
print("-" * 65)

# Test 1: Duplicate rejection.
assert duplicates == 5

print("Duplicate event handling verified.")


# Test 2: Delayed event handling.
assert late_events == 10

print("Delayed event handling verified.")


# Test 3: Sliding window capacity.
assert len(window) <= window_size

print("Sliding window capacity verified.")


# Test 4: Exact product accounting.
assert sum(exact_product_counts.values()) == processed_events

print("Exact product accounting verified.")


# Test 5: CMS should not underestimate.
for product in products:

    assert (
        cms.estimate(product)
        >= exact_product_counts[product]
    )

print("Count-Min Sketch frequency checks passed.")


# Test 6: HLL estimate should be positive.
assert hll.estimate() > 0

print("HyperLogLog estimate check passed.")


# Test 7: Exact visitor reference.
assert len(exact_visitors) <= processed_events

print("Exact distinct visitor reference verified.")


# ------------------------------------------------------------
# 14. SESSION SUMMARY
# ------------------------------------------------------------

print("\n8. SESSION SUMMARY")
print("-" * 65)

print("Event replay completed.")
print("Sliding-window analytics completed.")
print("Count-Min Sketch integrated.")
print("HyperLogLog integrated.")
print("Duplicate policy tested.")
print("Delayed event policy tested.")
print("Burst and demand-shift events processed.")
print("Exact reference comparison completed.")


# ------------------------------------------------------------
# 15. SESSION COMPLETION
# ------------------------------------------------------------

print("\n" + "=" * 75)
print("SESSION 30 MODULE COMPLETED")
print("=" * 75)
