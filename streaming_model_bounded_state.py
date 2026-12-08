
import random
import hashlib
import csv
import sys
import time


# ============================================================
# SMART MARKETPLACE
# SESSION 25 - STREAMING MODEL AND BOUNDED STATE
# ============================================================

RANDOM_SEED = 42

random.seed(RANDOM_SEED)


# ------------------------------------------------------------
# 1. MARKETPLACE EVENT GENERATOR
# ------------------------------------------------------------

EVENT_TYPES = ["search", "view", "purchase"]

CATEGORIES = [
    "Electronics",
    "Fashion",
    "Books",
    "Home"
]

SEARCH_QUERIES = [
    "laptop",
    "mobile",
    "headphones",
    "keyboard",
    "shoes",
    "python books",
    "chair",
    "smart watch"
]


def generate_events(number_of_events):
    """
    Generate events one at a time.

    This function does not create a list containing
    all events in advance.
    """

    for event_number in range(1, number_of_events + 1):

        event = {
            "event_id": event_number,
            "user_id": f"user_{random.randint(1, 1500)}",
            "event_type": random.choice(EVENT_TYPES),
            "category": random.choice(CATEGORIES),
            "query": random.choice(SEARCH_QUERIES),
            "latency": random.uniform(10, 1000)
        }

        yield event


# ------------------------------------------------------------
# 2. COUNT-MIN SKETCH
# ------------------------------------------------------------

class CountMinSketch:

    def __init__(self, width=100, depth=4):

        self.width = width
        self.depth = depth

        self.table = [
            [0] * width
            for _ in range(depth)
        ]

    def get_position(self, value, row):

        text = f"{row}:{value}".encode("utf-8")

        digest = hashlib.blake2b(
            text,
            digest_size=8
        ).digest()

        number = int.from_bytes(
            digest,
            byteorder="big"
        )

        return number % self.width

    def update(self, value):

        for row in range(self.depth):

            position = self.get_position(value, row)

            self.table[row][position] += 1

    def estimate(self, value):

        estimates = []

        for row in range(self.depth):

            position = self.get_position(value, row)

            estimates.append(
                self.table[row][position]
            )

        return min(estimates)


# ------------------------------------------------------------
# 3. SIMPLE HYPERLOGLOG SKETCH
# ------------------------------------------------------------

class HyperLogLog:

    def __init__(self, number_of_registers=64):

        self.number_of_registers = number_of_registers

        self.registers = [
            0
        ] * number_of_registers

        self.bits = number_of_registers.bit_length() - 1

    def add(self, value):

        text = str(value).encode("utf-8")

        digest = hashlib.blake2b(
            text,
            digest_size=8
        ).digest()

        number = int.from_bytes(
            digest,
            byteorder="big"
        )

        index = number >> (64 - self.bits)

        remaining = (
            number << self.bits
        ) & ((1 << 64) - 1)

        if remaining == 0:
            rank = 64 - self.bits + 1
        else:
            rank = 1

            while (
                remaining & (1 << 63)
            ) == 0:

                rank += 1
                remaining = (remaining << 1) & ((1 << 64) - 1)

        self.registers[index] = max(
            self.registers[index],
            rank
        )

    def estimate(self):

        m = self.number_of_registers

        if m == 16:
            alpha = 0.673
        elif m == 32:
            alpha = 0.697
        elif m == 64:
            alpha = 0.709
        else:
            alpha = 0.7213 / (1 + 1.079 / m)

        total = sum(
            2 ** (-register)
            for register in self.registers
        )

        estimate = alpha * m * m / total

        # Small-range correction
        zero_registers = self.registers.count(0)

        if estimate <= 2.5 * m and zero_registers > 0:

            estimate = m * math_log(
                m / zero_registers
            )

        return round(estimate)


def math_log(value):
    """
    Small helper to keep the HyperLogLog correction readable.
    """
    import math
    return math.log(value)


# ------------------------------------------------------------
# 4. FIXED-SIZE LATENCY HISTOGRAM
# ------------------------------------------------------------

class LatencyHistogram:

    def __init__(self):

        self.boundaries = [
            50, 100, 200, 300, 500, 750, 1000
        ]

        self.counts = [
            0
        ] * (len(self.boundaries) + 1)

    def add(self, latency):

        for index, boundary in enumerate(self.boundaries):

            if latency <= boundary:

                self.counts[index] += 1
                return

        self.counts[-1] += 1


# ------------------------------------------------------------
# 5. STREAMING ANALYTICS PROCESSOR
# ------------------------------------------------------------

class StreamingProcessor:

    def __init__(self):

        # Fixed-size event counters
        self.event_counts = {
            event_type: 0
            for event_type in EVENT_TYPES
        }

        # Fixed-size category counters
        self.category_counts = {
            category: 0
            for category in CATEGORIES
        }

        # Compact query-frequency sketch
        self.query_sketch = CountMinSketch(
            width=100,
            depth=4
        )

        # Compact unique visitor estimator
        self.visitor_sketch = HyperLogLog(
            number_of_registers=64
        )

        # Fixed-size latency summary
        self.latency_histogram = LatencyHistogram()

        self.processed_events = 0

    def process_event(self, event):

        self.processed_events += 1

        self.event_counts[event["event_type"]] += 1

        self.category_counts[event["category"]] += 1

        self.query_sketch.update(event["query"])

        self.visitor_sketch.add(event["user_id"])

        self.latency_histogram.add(event["latency"])

        # IMPORTANT:
        # The event is processed immediately.
        # It is not appended to a list or retained.


# ------------------------------------------------------------
# 6. MEMORY ESTIMATION
# ------------------------------------------------------------

def estimate_processor_memory(processor):

    total = sys.getsizeof(processor)

    total += sys.getsizeof(processor.event_counts)

    for key, value in processor.event_counts.items():
        total += sys.getsizeof(key)
        total += sys.getsizeof(value)

    total += sys.getsizeof(processor.category_counts)

    for key, value in processor.category_counts.items():
        total += sys.getsizeof(key)
        total += sys.getsizeof(value)

    total += sys.getsizeof(processor.query_sketch.table)

    for row in processor.query_sketch.table:
        total += sys.getsizeof(row)

        for value in row:
            total += sys.getsizeof(value)

    total += sys.getsizeof(
        processor.visitor_sketch.registers
    )

    for value in processor.visitor_sketch.registers:
        total += sys.getsizeof(value)

    total += sys.getsizeof(
        processor.latency_histogram.counts
    )

    for value in processor.latency_histogram.counts:
        total += sys.getsizeof(value)

    return total


# ------------------------------------------------------------
# 7. RUN A STREAM EXPERIMENT
# ------------------------------------------------------------

def run_stream_experiment(number_of_events):

    processor = StreamingProcessor()

    start_time = time.perf_counter()

    for event in generate_events(number_of_events):

        processor.process_event(event)

    elapsed_time = (
        time.perf_counter() - start_time
    ) * 1000

    memory_bytes = estimate_processor_memory(processor)

    return processor, elapsed_time, memory_bytes


# ------------------------------------------------------------
# 8. REPLAY EVENTS AND SAVE A SEPARATE DISK LOG
# ------------------------------------------------------------

def replay_and_save_log(number_of_events, filename):

    processor = StreamingProcessor()

    with open(
        filename,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        fieldnames = [
            "event_id",
            "user_id",
            "event_type",
            "category",
            "query",
            "latency"
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        for event in generate_events(number_of_events):

            # Save raw event history to disk.
            writer.writerow(event)

            # Process the same event immediately.
            processor.process_event(event)

    return processor


# ------------------------------------------------------------
# 9. MAIN PROGRAM
# ------------------------------------------------------------

print("=" * 75)
print("SESSION 25 - STREAMING MODEL AND BOUNDED STATE")
print("=" * 75)


# ------------------------------------------------------------
# EXPERIMENT 1: STREAMING MODEL
# ------------------------------------------------------------

print("\n1. STREAMING MODEL")
print("-" * 75)

print("Events are generated one at a time.")
print("Each event is processed in a single pass.")
print("Raw events are not retained in processor memory.")
print("Analytics state uses fixed-size counters and sketches.")


# ------------------------------------------------------------
# EXPERIMENT 2: INCREASING STREAM LENGTHS
# ------------------------------------------------------------

print("\n2. STREAM LENGTH EXPERIMENT")
print("-" * 75)

stream_sizes = [
    1000,
    5000,
    20000
]

print(
    f"{'Events':<15}"
    f"{'Processed':<15}"
    f"{'Time (ms)':<18}"
    f"{'State memory (bytes)':<25}"
)

print("-" * 73)

experiment_results = []

for number_of_events in stream_sizes:

    processor, elapsed_time, memory_bytes = (
        run_stream_experiment(number_of_events)
    )

    experiment_results.append(
        (number_of_events, elapsed_time, memory_bytes)
    )

    print(
        f"{number_of_events:<15}"
        f"{processor.processed_events:<15}"
        f"{elapsed_time:<18.3f}"
        f"{memory_bytes:<25}"
    )


# ------------------------------------------------------------
# EXPERIMENT 3: SUMMARY OUTPUT
# ------------------------------------------------------------

print("\n3. STREAMING ANALYTICS SUMMARY")
print("-" * 75)

final_processor, final_time, final_memory = (
    run_stream_experiment(20000)
)

print("Total events processed:", final_processor.processed_events)

print("\nEvent counts:")

for event_type, count in final_processor.event_counts.items():

    print(f"{event_type}: {count}")


print("\nCategory counts:")

for category, count in final_processor.category_counts.items():

    print(f"{category}: {count}")


print("\nEstimated query frequency:")

for query in SEARCH_QUERIES:

    print(
        query,
        "->",
        final_processor.query_sketch.estimate(query)
    )


print(
    "\nEstimated unique visitors:",
    final_processor.visitor_sketch.estimate()
)


print("\nLatency histogram:")

for index, count in enumerate(
    final_processor.latency_histogram.counts
):

    if index == 0:
        label = f"Up to {final_processor.latency_histogram.boundaries[index]} ms"

    elif index < len(final_processor.latency_histogram.boundaries):
        lower = final_processor.latency_histogram.boundaries[index - 1]
        upper = final_processor.latency_histogram.boundaries[index]
        label = f"{lower} to {upper} ms"

    else:
        label = (
            f"Above "
            f"{final_processor.latency_histogram.boundaries[-1]} ms"
        )

    print(f"{label}: {count}")


# ------------------------------------------------------------
# EXPERIMENT 4: SAVE RAW EVENTS SEPARATELY
# ------------------------------------------------------------

print("\n4. DISK LOG AND ANALYTICS MEMORY")
print("-" * 75)

log_filename = "session25_event_log.csv"

logged_processor = replay_and_save_log(
    20000,
    log_filename
)

print("Raw event log saved to:", log_filename)

print(
    "Events written to disk:",
    logged_processor.processed_events
)

print(
    "Events retained in processor:",
    "0 raw event records"
)

print(
    "Analytics processor state memory:",
    estimate_processor_memory(logged_processor),
    "bytes"
)


# ------------------------------------------------------------
# EXPERIMENT 5: BOUNDED STATE CHECKS
# ------------------------------------------------------------

print("\n5. BOUNDED STATE CHECKS")
print("-" * 75)

assert final_processor.processed_events == 20000

assert len(final_processor.event_counts) == len(EVENT_TYPES)

assert len(final_processor.category_counts) == len(CATEGORIES)

assert len(final_processor.query_sketch.table) == 4

assert all(
    len(row) == 100
    for row in final_processor.query_sketch.table
)

assert len(final_processor.visitor_sketch.registers) == 64

assert len(final_processor.latency_histogram.counts) == 8

assert sum(final_processor.event_counts.values()) == 20000

assert sum(final_processor.category_counts.values()) == 20000

assert sum(final_processor.latency_histogram.counts) == 20000

assert logged_processor.processed_events == 20000

print("Single-pass event processing verified.")
print("Fixed-size event counters verified.")
print("Fixed-size category counters verified.")
print("Count-Min Sketch bounded state verified.")
print("HyperLogLog bounded state verified.")
print("Fixed-size latency histogram verified.")
print("All 20,000 events processed successfully.")
print("Raw events are not retained in processor memory.")
print("Disk event log is separate from analytics state.")


# ------------------------------------------------------------
# FINAL RESULT
# ------------------------------------------------------------

print("\n" + "=" * 75)
print("SESSION 25 MODULE COMPLETED")
print("=" * 75)
