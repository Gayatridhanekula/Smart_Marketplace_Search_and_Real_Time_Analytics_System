
import random
from collections import deque, Counter


# ============================================================
# SMART MARKETPLACE
# SESSION 29 - ONLINE DECISIONS AND CONCEPT DRIFT
# ============================================================

random.seed(29)


# ------------------------------------------------------------
# 1. LRU CACHE
# ------------------------------------------------------------

class LRUCache:

    def __init__(self, capacity):

        self.capacity = capacity
        self.cache = []

        self.hits = 0
        self.misses = 0

    def access(self, item):

        if item in self.cache:

            self.hits += 1

            # Move recently used item to the end.
            self.cache.remove(item)
            self.cache.append(item)

        else:

            self.misses += 1

            if len(self.cache) >= self.capacity:

                self.cache.pop(0)

            self.cache.append(item)

    def hit_rate(self):

        total = self.hits + self.misses

        if total == 0:
            return 0

        return self.hits / total * 100


# ------------------------------------------------------------
# 2. OFFLINE OPTIMAL CACHE
# ------------------------------------------------------------

class OptimalCache:

    def __init__(self, capacity):

        self.capacity = capacity
        self.cache = []

        self.hits = 0
        self.misses = 0

    def access(self, item, remaining_requests):

        if item in self.cache:

            self.hits += 1

        else:

            self.misses += 1

            if len(self.cache) >= self.capacity:

                # Find the next future use of each cached item.
                future_positions = {}

                for cached_item in self.cache:

                    try:

                        future_positions[cached_item] = (
                            remaining_requests.index(cached_item)
                        )

                    except ValueError:

                        future_positions[cached_item] = float("inf")

                # Evict the item used farthest in the future.
                item_to_remove = max(
                    future_positions,
                    key=future_positions.get
                )

                self.cache.remove(item_to_remove)

            self.cache.append(item)

    def hit_rate(self):

        total = self.hits + self.misses

        if total == 0:
            return 0

        return self.hits / total * 100


# ------------------------------------------------------------
# 3. CACHE EXPERIMENT
# ------------------------------------------------------------

print("=" * 75)
print("SMART MARKETPLACE - SESSION 29")
print("ONLINE DECISIONS AND CONCEPT DRIFT")
print("=" * 75)

print("\n1. CACHE REPLACEMENT EXPERIMENT")
print("-" * 65)

requests = [
    "Mobile", "Laptop", "Mobile", "Mouse",
    "Keyboard", "Mobile", "Laptop", "Mouse",
    "Tablet", "Mobile", "Laptop", "Keyboard",
    "Mobile", "Mouse", "Tablet", "Laptop"
]

capacity = 3

lru = LRUCache(capacity)
optimal = OptimalCache(capacity)

for index, item in enumerate(requests):

    lru.access(item)

    remaining = requests[index + 1:]

    optimal.access(item, remaining)

print("Total requests:", len(requests))
print("Cache capacity:", capacity)

print("\nLRU Results")
print("Hits:", lru.hits)
print("Misses:", lru.misses)
print("Hit rate:", round(lru.hit_rate(), 2), "%")

print("\nOffline Optimal Results")
print("Hits:", optimal.hits)
print("Misses:", optimal.misses)
print("Hit rate:", round(optimal.hit_rate(), 2), "%")


# ------------------------------------------------------------
# 4. GENERATE PRODUCT DEMAND WITH CONCEPT DRIFT
# ------------------------------------------------------------

print("\n2. PRODUCT DEMAND AND CONCEPT DRIFT")
print("-" * 65)

products = [
    "Mobile",
    "Laptop",
    "Headphones"
]

stream = []

# First phase: Mobile is highly popular.
for _ in range(500):

    stream.append(
        random.choices(
            products,
            weights=[0.80, 0.15, 0.05]
        )[0]
    )

# Second phase: Laptop becomes highly popular.
for _ in range(500):

    stream.append(
        random.choices(
            products,
            weights=[0.10, 0.80, 0.10]
        )[0]
    )

print("Total product events:", len(stream))
print("Demand distribution changes after event 500.")


# ------------------------------------------------------------
# 5. SLIDING WINDOW FREQUENCY MONITOR
# ------------------------------------------------------------

print("\n3. SLIDING WINDOW FREQUENCY MONITOR")
print("-" * 65)

window_size = 100

window = deque()
window_counts = Counter()

mobile_frequency = []
laptop_frequency = []

for item in stream:

    window.append(item)
    window_counts[item] += 1

    if len(window) > window_size:

        old_item = window.popleft()
        window_counts[old_item] -= 1

        if window_counts[old_item] == 0:
            del window_counts[old_item]

    if len(window) == window_size:

        mobile_frequency.append(
            window_counts["Mobile"] / window_size
        )

        laptop_frequency.append(
            window_counts["Laptop"] / window_size
        )


print("Window size:", window_size)
print("Number of full windows:", len(mobile_frequency))

print(
    "Initial Mobile frequency:",
    round(mobile_frequency[0], 3)
)

print(
    "Final Mobile frequency:",
    round(mobile_frequency[-1], 3)
)

print(
    "Initial Laptop frequency:",
    round(laptop_frequency[0], 3)
)

print(
    "Final Laptop frequency:",
    round(laptop_frequency[-1], 3)
)


# ------------------------------------------------------------
# 6. CONCEPT DRIFT DETECTION
# ------------------------------------------------------------

print("\n4. CONCEPT DRIFT DETECTION")
print("-" * 65)

# Detect when the sliding-window Laptop frequency
# becomes greater than the Mobile frequency.

detected_position = None

for index in range(len(laptop_frequency)):

    if laptop_frequency[index] > mobile_frequency[index]:

        detected_position = index + window_size

        break

if detected_position is not None:

    print("Concept drift detected.")

    print(
        "Detection position:",
        detected_position
    )

    detection_delay = detected_position - 500

    print(
        "Detection delay after actual drift:",
        detection_delay,
        "events"
    )

else:

    print("Concept drift was not detected.")

    detection_delay = None


# ------------------------------------------------------------
# 7. FALSE ALARM MEASUREMENT
# ------------------------------------------------------------

print("\n5. FALSE ALARM MEASUREMENT")
print("-" * 65)

# Before event 500, Laptop should not become more popular
# than Mobile in the monitored sliding window.

false_alarms = 0

for index in range(min(500 - window_size + 1,
                       len(laptop_frequency))):

    if laptop_frequency[index] > mobile_frequency[index]:

        false_alarms += 1

print("Pre-drift windows checked:",
      min(500 - window_size + 1, len(laptop_frequency)))

print("False alarm windows:", false_alarms)


# ------------------------------------------------------------
# 8. THRESHOLD-BASED ONLINE DECISION
# ------------------------------------------------------------

print("\n6. ONLINE PRODUCT PROMOTION DECISION")
print("-" * 65)

promotion_threshold = 0.50

for product in products:

    frequency = window_counts[product] / window_size

    if frequency >= promotion_threshold:

        print(
            product,
            "-> PROMOTE"
        )

    else:

        print(
            product,
            "-> NORMAL"
        )


# ------------------------------------------------------------
# 9. CORRECTNESS TESTS
# ------------------------------------------------------------

print("\n7. CORRECTNESS TESTS")
print("-" * 65)

# Test 1: Cache hit and miss accounting.

test_cache = LRUCache(capacity=2)

test_cache.access("A")
test_cache.access("B")
test_cache.access("A")
test_cache.access("C")

assert test_cache.hits == 1
assert test_cache.misses == 3

print("LRU cache accounting test passed.")


# Test 2: Optimal cache must be no worse than LRU
# on this same request sequence.

assert optimal.hits >= lru.hits

print("Offline Optimal versus LRU test passed.")


# Test 3: Sliding window must retain exactly 100 events.

assert len(window) == window_size

print("Sliding window size test passed.")


# Test 4: Window counts must equal retained events.

assert sum(window_counts.values()) == window_size

print("Sliding window frequency test passed.")


# Test 5: Frequency values must be between zero and one.

for frequency in mobile_frequency + laptop_frequency:

    assert 0 <= frequency <= 1

print("Sliding window frequency range test passed.")


# Test 6: Concept drift should be detected.

assert detected_position is not None

print("Concept drift detection test passed.")


# ------------------------------------------------------------
# 10. IMPORTANT LIMITATIONS
# ------------------------------------------------------------

print("\n8. IMPORTANT LIMITATIONS")
print("-" * 65)

print("LRU makes decisions using past requests.")
print("Offline Optimal uses future requests and is not deployable online.")
print("Sliding windows track recent product demand.")
print("Concept drift detection depends on the selected threshold.")
print("Detection delay and false alarms are measured separately.")
print("Measured cache hit rates are not theoretical guarantees.")


# ------------------------------------------------------------
# 11. SESSION COMPLETION
# ------------------------------------------------------------

print("\n" + "=" * 75)
print("SESSION 29 MODULE COMPLETED")
print("=" * 75)
