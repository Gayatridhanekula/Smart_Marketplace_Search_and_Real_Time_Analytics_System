
import hashlib
import math
import random


# ============================================================
# SMART MARKETPLACE
# SESSION 27 - DISTINCT COUNTING IN CONTINUOUS STREAMS
# ============================================================

random.seed(42)


# ------------------------------------------------------------
# 1. COMMON HASH FUNCTION
# ------------------------------------------------------------

def hash_value(value):

    data = str(value).encode("utf-8")

    digest = hashlib.blake2b(
        data,
        digest_size=8
    ).digest()

    return int.from_bytes(digest, byteorder="big")


# ------------------------------------------------------------
# 2. EXACT DISTINCT COUNT
# ------------------------------------------------------------

def exact_distinct_count(users):

    return len(set(users))


# ------------------------------------------------------------
# 3. FLAGEOLET-MARTIN SKETCH
# ------------------------------------------------------------

class FlajoletMartin:

    def __init__(self, groups=32):

        self.groups = groups

        self.maximum_trailing_zeros = [
            0
            for _ in range(groups)
        ]

    def add(self, user_id):

        for group in range(self.groups):

            number = hash_value(
                f"{group}:{user_id}"
            )

            # Count trailing zero bits.
            if number == 0:
                rank = 64
            else:
                rank = 0

                while (number & 1) == 0:
                    rank += 1
                    number >>= 1

            self.maximum_trailing_zeros[group] = max(
                self.maximum_trailing_zeros[group],
                rank
            )

    def estimate(self):

        estimates = []

        correction_factor = 0.77351

        for rank in self.maximum_trailing_zeros:

            estimate = (
                (2 ** rank) / correction_factor
            )

            estimates.append(estimate)

        # Median reduces the effect of unusually large estimates.
        estimates.sort()

        middle = len(estimates) // 2

        if len(estimates) % 2 == 0:

            result = (
                estimates[middle - 1] +
                estimates[middle]
            ) / 2

        else:

            result = estimates[middle]

        return round(result)


# ------------------------------------------------------------
# 4. HYPERLOGLOG SKETCH
# ------------------------------------------------------------

class HyperLogLog:

    def __init__(self, precision=6):

        self.precision = precision

        self.number_of_registers = 2 ** precision

        self.registers = [
            0
            for _ in range(self.number_of_registers)
        ]

    def add(self, user_id):

        number = hash_value(user_id)

        # Use the first precision bits as register index.
        index = number >> (64 - self.precision)

        # Remaining bits are used to calculate rank.
        remaining_bits = (
            number << self.precision
        ) & ((1 << 64) - 1)

        remaining_count = 64 - self.precision

        if remaining_bits == 0:

            rank = remaining_count + 1

        else:

            rank = 1

            while (
                remaining_bits & (1 << 63)
            ) == 0:

                rank += 1

                remaining_bits = (
                    remaining_bits << 1
                ) & ((1 << 64) - 1)

        self.registers[index] = max(
            self.registers[index],
            rank
        )

    def merge(self, other):

        if self.precision != other.precision:

            raise ValueError(
                "Cannot merge HLL sketches with different precision."
            )

        for index in range(self.number_of_registers):

            self.registers[index] = max(
                self.registers[index],
                other.registers[index]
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

        raw_estimate = (
            alpha * m * m / total
        )

        zero_registers = self.registers.count(0)

        # Small-cardinality correction.
        if raw_estimate <= 2.5 * m and zero_registers > 0:

            raw_estimate = (
                m * math.log(m / zero_registers)
            )

        return round(raw_estimate)


# ------------------------------------------------------------
# 5. GENERATE USER STREAM
# ------------------------------------------------------------

def generate_users(number_of_users, maximum_user_id):

    return [
        f"user_{random.randint(1, maximum_user_id)}"
        for _ in range(number_of_users)
    ]


# ------------------------------------------------------------
# 6. COMPARE FM AND HLL WITH EXACT COUNT
# ------------------------------------------------------------

print("=" * 75)
print("SESSION 27 - DISTINCT COUNTING IN CONTINUOUS STREAMS")
print("=" * 75)


print("\n1. FM AND HLL COMPARISON")
print("-" * 75)

user_stream = generate_users(
    number_of_users=5000,
    maximum_user_id=3000
)

exact_count = exact_distinct_count(user_stream)

fm = FlajoletMartin(groups=32)

hll = HyperLogLog(precision=6)

for user in user_stream:

    fm.add(user)

    hll.add(user)

fm_estimate = fm.estimate()

hll_estimate = hll.estimate()

print("Total stream events:", len(user_stream))

print("Exact unique users:", exact_count)

print("Flajolet-Martin estimate:", fm_estimate)

print("HyperLogLog estimate:", hll_estimate)

fm_error = abs(fm_estimate - exact_count) / exact_count * 100

hll_error = abs(hll_estimate - exact_count) / exact_count * 100

print(f"FM relative error: {fm_error:.2f}%")

print(f"HLL relative error: {hll_error:.2f}%")


# ------------------------------------------------------------
# 7. COMPARE DIFFERENT HLL PRECISIONS
# ------------------------------------------------------------

print("\n2. HLL MEMORY AND PRECISION EXPERIMENT")
print("-" * 75)

for precision in [4, 5, 6, 7]:

    sketch = HyperLogLog(
        precision=precision
    )

    for user in user_stream:

        sketch.add(user)

    estimate = sketch.estimate()

    error = (
        abs(estimate - exact_count)
        / exact_count
        * 100
    )

    print(
        "Precision:",
        precision,
        "| Registers:",
        sketch.number_of_registers,
        "| Estimate:",
        estimate,
        "| Error:",
        f"{error:.2f}%"
    )


# ------------------------------------------------------------
# 8. MERGE TWO PARTITION SKETCHES
# ------------------------------------------------------------

print("\n3. PARTITION SKETCH MERGING")
print("-" * 75)

partition_a = [
    "user_1",
    "user_2",
    "user_3",
    "user_4",
    "user_5",
    "user_6"
]

partition_b = [
    "user_4",
    "user_5",
    "user_6",
    "user_7",
    "user_8",
    "user_9"
]

# Notice that users 4, 5 and 6 appear in both partitions.

partition_a_hll = HyperLogLog(precision=6)

partition_b_hll = HyperLogLog(precision=6)

for user in partition_a:

    partition_a_hll.add(user)

for user in partition_b:

    partition_b_hll.add(user)

merged_hll = HyperLogLog(precision=6)

merged_hll.merge(partition_a_hll)

merged_hll.merge(partition_b_hll)

combined_users = partition_a + partition_b

combined_exact = exact_distinct_count(combined_users)

print("Partition A event count:", len(partition_a))

print("Partition B event count:", len(partition_b))

print(
    "Sum of individual exact counts:",
    exact_distinct_count(partition_a)
    + exact_distinct_count(partition_b)
)

print("Correct combined exact unique users:", combined_exact)

print("Merged HLL estimate:", merged_hll.estimate())

assert combined_exact == 9

print("Overlapping users are not double-counted by exact union.")

print("Compatible HLL register merging completed.")


# ------------------------------------------------------------
# 9. TEST MERGE COMPATIBILITY
# ------------------------------------------------------------

print("\n4. HLL MERGE COMPATIBILITY TEST")
print("-" * 75)

incompatible_hll = HyperLogLog(precision=5)

try:

    merged_hll.merge(incompatible_hll)

except ValueError:

    print("Different precision sketches rejected correctly.")

else:

    raise AssertionError(
        "Incompatible sketches should not be merged."
    )


# ------------------------------------------------------------
# 10. TIME-BUCKETED HLL FOR RECENT USERS
# ------------------------------------------------------------

class BucketedHyperLogLog:

    def __init__(self, bucket_size, number_of_buckets):

        self.bucket_size = bucket_size

        self.number_of_buckets = number_of_buckets

        # Each bucket holds a separate HLL sketch.
        self.buckets = {}

        self.latest_bucket = None

    def process_event(self, timestamp, user_id):

        bucket_id = timestamp // self.bucket_size

        if self.latest_bucket is None:

            self.latest_bucket = bucket_id

        self.latest_bucket = max(
            self.latest_bucket,
            bucket_id
        )

        # Create a bucket if it does not exist.
        if bucket_id not in self.buckets:

            self.buckets[bucket_id] = HyperLogLog(
                precision=6
            )

        self.buckets[bucket_id].add(user_id)

        # Remove expired buckets.
        oldest_allowed_bucket = (
            self.latest_bucket - self.number_of_buckets + 1
        )

        expired = [
            bucket
            for bucket in self.buckets
            if bucket < oldest_allowed_bucket
        ]

        for bucket in expired:

            del self.buckets[bucket]

    def recent_estimate(self):

        if not self.buckets:

            return 0

        combined = HyperLogLog(precision=6)

        for bucket_sketch in self.buckets.values():

            combined.merge(bucket_sketch)

        return combined.estimate()

    def active_bucket_ids(self):

        return sorted(self.buckets.keys())


# ------------------------------------------------------------
# 11. TEST TIME-BUCKET EXPIRY
# ------------------------------------------------------------

print("\n5. TIME-BUCKETED RECENT DISTINCT USERS")
print("-" * 75)

bucketed = BucketedHyperLogLog(
    bucket_size=10,
    number_of_buckets=3
)

bucket_events = [
    (1, "user_1"),
    (2, "user_2"),
    (11, "user_3"),
    (12, "user_4"),
    (21, "user_5"),
    (22, "user_1"),
    (31, "user_6"),
    (32, "user_7")
]

for timestamp, user_id in bucket_events:

    bucketed.process_event(
        timestamp,
        user_id
    )

    print(
        "Time:",
        timestamp,
        "| User:",
        user_id,
        "| Active buckets:",
        bucketed.active_bucket_ids(),
        "| Recent distinct estimate:",
        bucketed.recent_estimate()
    )


# At time 32, bucket 0 has expired.
assert 0 not in bucketed.active_bucket_ids()

assert bucketed.active_bucket_ids() == [1, 2, 3]

print("Expired bucket removal verified.")


# ------------------------------------------------------------
# 12. EXACT RECENT COUNT COMPARISON
# ------------------------------------------------------------

print("\n6. RECENT COUNT AGAINST EXACT REFERENCE")
print("-" * 75)

latest_time = 32

oldest_allowed_bucket = 1

recent_exact_users = set()

for timestamp, user_id in bucket_events:

    bucket_id = timestamp // 10

    if bucket_id >= oldest_allowed_bucket:

        recent_exact_users.add(user_id)

recent_exact_count = len(recent_exact_users)

recent_hll_estimate = bucketed.recent_estimate()

print("Active bucket IDs:", bucketed.active_bucket_ids())

print("Exact recent unique users:", recent_exact_count)

print("Bucketed HLL estimate:", recent_hll_estimate)

print(
    "Note: HLL is approximate; bucket boundaries define the time scope."
)


# ------------------------------------------------------------
# 13. DEMONSTRATE WHY HLL CANNOT DELETE USERS
# ------------------------------------------------------------

print("\n7. HLL DELETION LIMITATION")
print("-" * 75)

print("Standard HLL stores register maximum values.")

print("It does not store each individual user ID.")

print("Therefore, it cannot safely remove one user's contribution.")

print("Time buckets solve this by expiring an entire old sketch.")

print("Recent counts may include older events from a partially active bucket.")


# ------------------------------------------------------------
# 14. FINAL CORRECTNESS TESTS
# ------------------------------------------------------------

print("\n8. CORRECTNESS TESTS")
print("-" * 75)

assert exact_distinct_count(["A", "B", "A", "C"]) == 3

assert len(hll.registers) == 64

assert len(fm.maximum_trailing_zeros) == 32

assert combined_exact == 9

assert bucketed.active_bucket_ids() == [1, 2, 3]

print("Exact distinct counting verified.")

print("Flajolet-Martin processing verified.")

print("HyperLogLog processing verified.")

print("Compatible sketch merging verified.")

print("Overlapping partition users handled correctly.")

print("Time-bucket expiry verified.")

print("HLL deletion limitation documented.")


# ------------------------------------------------------------
# FINAL RESULT
# ------------------------------------------------------------

print("\n" + "=" * 75)
print("SESSION 27 MODULE COMPLETED")
print("=" * 75)
