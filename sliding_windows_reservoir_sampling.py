
from collections import deque, Counter
import random


# ============================================================
# SMART MARKETPLACE
# SESSION 26 - SLIDING WINDOWS AND RESERVOIR SAMPLING
# ============================================================

random.seed(42)


# ------------------------------------------------------------
# 1. SAMPLE MARKETPLACE EVENTS
# ------------------------------------------------------------

events = [
    {"time": 1, "category": "Electronics"},
    {"time": 2, "category": "Fashion"},
    {"time": 4, "category": "Electronics"},
    {"time": 6, "category": "Books"},
    {"time": 8, "category": "Electronics"},
    {"time": 10, "category": "Fashion"},
    {"time": 12, "category": "Books"},
    {"time": 14, "category": "Electronics"},
    {"time": 16, "category": "Fashion"},
    {"time": 18, "category": "Books"},
]


# ------------------------------------------------------------
# 2. SLIDING WINDOW TREND COUNTER
# ------------------------------------------------------------

class SlidingWindowCounter:

    def __init__(self, window_size):

        self.window_size = window_size

        # Stores only events inside the current window.
        self.window_events = deque()

        # Stores category counts for the current window.
        self.category_counts = Counter()

        self.latest_time = None

        self.late_events_dropped = 0

    def process_event(self, event):

        event_time = event["time"]
        category = event["category"]

        # This implementation uses event-time ordering.
        # Out-of-order events are dropped.
        if (
            self.latest_time is not None
            and event_time < self.latest_time
        ):

            self.late_events_dropped += 1
            return False

        self.latest_time = event_time

        # Add the new event.
        self.window_events.append(event)

        self.category_counts[category] += 1

        # Window definition:
        # [latest_time - window_size, latest_time]
        #
        # An event exactly at the left boundary is retained.
        # An event older than the left boundary is removed.

        boundary = self.latest_time - self.window_size

        while (
            self.window_events
            and self.window_events[0]["time"] < boundary
        ):

            old_event = self.window_events.popleft()

            old_category = old_event["category"]

            self.category_counts[old_category] -= 1

            if self.category_counts[old_category] == 0:
                del self.category_counts[old_category]

        return True

    def get_counts(self):

        return dict(self.category_counts)

    def get_window_events(self):

        return list(self.window_events)


# ------------------------------------------------------------
# 3. RESERVOIR SAMPLING
# ------------------------------------------------------------

class ReservoirSampler:

    def __init__(self, sample_size):

        self.sample_size = sample_size

        self.sample = []

        self.items_seen = 0

    def add(self, item):

        self.items_seen += 1

        # Fill the reservoir initially.
        if len(self.sample) < self.sample_size:

            self.sample.append(item)
            return

        # Choose a random position from all items seen.
        position = random.randint(
            1,
            self.items_seen
        )

        # Replace an existing sample item only
        # when the selected position is inside the reservoir.
        if position <= self.sample_size:

            self.sample[position - 1] = item

    def get_sample(self):

        return list(self.sample)


# ------------------------------------------------------------
# 4. RUN SLIDING WINDOW EXPERIMENT
# ------------------------------------------------------------

print("=" * 75)
print("SESSION 26 - SLIDING WINDOWS AND RESERVOIR SAMPLING")
print("=" * 75)


print("\n1. SLIDING WINDOW EXPERIMENT")
print("-" * 75)

window = SlidingWindowCounter(window_size=5)

for event in events:

    window.process_event(event)

    print(
        "Time:",
        event["time"],
        "| Category:",
        event["category"],
        "| Current window counts:",
        window.get_counts()
    )


# ------------------------------------------------------------
# 5. TEST EXACT WINDOW BOUNDARY
# ------------------------------------------------------------

print("\n2. WINDOW BOUNDARY TEST")
print("-" * 75)

boundary_window = SlidingWindowCounter(window_size=5)

boundary_events = [
    {"time": 10, "category": "Electronics"},
    {"time": 12, "category": "Fashion"},
    {"time": 15, "category": "Books"},
]

for event in boundary_events:

    boundary_window.process_event(event)

print("Current time: 15")
print("Window size: 5")
print("Window interval: [10, 15]")

print("Events retained:", boundary_window.get_window_events())

assert len(boundary_window.get_window_events()) == 3

print("Event at exact boundary time 10 was retained.")

# Add an event at time 16.
# The new window is [11, 16].
# The event at time 10 must now expire.

boundary_window.process_event(
    {"time": 16, "category": "Electronics"}
)

retained_times = [
    event["time"]
    for event in boundary_window.get_window_events()
]

print("After advancing time to 16:", retained_times)

assert 10 not in retained_times
assert 12 in retained_times
assert 15 in retained_times
assert 16 in retained_times

print("Expired event removal verified.")


# ------------------------------------------------------------
# 6. LATE EVENT TEST
# ------------------------------------------------------------

print("\n3. LATE EVENT HANDLING")
print("-" * 75)

late_window = SlidingWindowCounter(window_size=5)

late_window.process_event(
    {"time": 10, "category": "Electronics"}
)

late_window.process_event(
    {"time": 12, "category": "Fashion"}
)

accepted = late_window.process_event(
    {"time": 11, "category": "Books"}
)

assert accepted is False
assert late_window.late_events_dropped == 1

print("Out-of-order event at time 11 was rejected.")
print("Late events dropped:", late_window.late_events_dropped)
print("Late-event policy: drop events older than latest event time.")


# ------------------------------------------------------------
# 7. WINDOW COUNTS AGAINST EXACT REFERENCE
# ------------------------------------------------------------

print("\n4. WINDOW ORACLE CORRECTNESS TEST")
print("-" * 75)

oracle_window = SlidingWindowCounter(window_size=5)

test_events = [
    {"time": 1, "category": "Books"},
    {"time": 3, "category": "Electronics"},
    {"time": 5, "category": "Books"},
    {"time": 7, "category": "Fashion"},
    {"time": 9, "category": "Electronics"},
    {"time": 11, "category": "Books"},
]

for event in test_events:
    oracle_window.process_event(event)

current_time = 11
boundary = current_time - 5

# Build an exact answer directly from the input fixture.
expected_events = [
    event
    for event in test_events
    if boundary <= event["time"] <= current_time
]

expected_counts = Counter(
    event["category"]
    for event in expected_events
)

observed_counts = Counter(
    oracle_window.get_counts()
)

print("Expected counts:", dict(expected_counts))
print("Observed counts:", dict(observed_counts))

assert expected_counts == observed_counts

print("Sliding window results match exact reference.")


# ------------------------------------------------------------
# 8. RESERVOIR SAMPLING EXPERIMENT
# ------------------------------------------------------------

print("\n5. RESERVOIR SAMPLING EXPERIMENT")
print("-" * 75)

sampler = ReservoirSampler(sample_size=5)

stream = list(range(1, 101))

for item in stream:
    sampler.add(item)

sample = sampler.get_sample()

print("Total stream items:", sampler.items_seen)
print("Reservoir size:", sampler.sample_size)
print("Reservoir sample:", sample)

assert len(sample) == 5
assert len(set(sample)) == 5
assert all(item in stream for item in sample)

print("Fixed-size reservoir verified.")


# ------------------------------------------------------------
# 9. RESERVOIR FAIRNESS TEST
# ------------------------------------------------------------

print("\n6. RESERVOIR INCLUSION FAIRNESS TEST")
print("-" * 75)

number_of_runs = 4000

stream_size = 10

sample_size = 3

inclusion_counts = {
    item: 0
    for item in range(1, stream_size + 1)
}

for run_number in range(number_of_runs):

    test_sampler = ReservoirSampler(
        sample_size=sample_size
    )

    for item in range(1, stream_size + 1):

        test_sampler.add(item)

    for selected_item in test_sampler.get_sample():

        inclusion_counts[selected_item] += 1


expected_inclusion = (
    number_of_runs * sample_size / stream_size
)

print("Repeated sampling runs:", number_of_runs)
print("Stream size:", stream_size)
print("Sample size:", sample_size)

print("\nItem inclusion frequencies:")

for item, count in inclusion_counts.items():

    print(
        "Item:",
        item,
        "| Selected:",
        count,
        "| Expected approximately:",
        round(expected_inclusion)
    )

# Allow statistical variation.
for count in inclusion_counts.values():

    assert abs(count - expected_inclusion) < 150

print("\nReservoir inclusion frequencies are reasonably balanced.")


# ------------------------------------------------------------
# 10. STATE AND TIME-SCOPE CHECKS
# ------------------------------------------------------------

print("\n7. STATE AND TIME-SCOPE CHECKS")
print("-" * 75)

assert len(sampler.get_sample()) == 5

assert sampler.items_seen == 100

assert len(oracle_window.get_window_events()) <= len(test_events)

print("Reservoir size remains fixed.")
print("Reservoir represents the entire stream seen so far.")
print("Sliding window retains only recent events.")
print("Sliding window and reservoir have different time scopes.")


# ------------------------------------------------------------
# FINAL RESULT
# ------------------------------------------------------------

print("\n" + "=" * 75)
print("SESSION 26 MODULE COMPLETED")
print("=" * 75)
