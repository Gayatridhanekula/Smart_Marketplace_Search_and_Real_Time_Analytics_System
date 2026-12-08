
import hashlib
import math
import random


# ==========================================================
# SMART MARKETPLACE
# SESSION 14 - HYPERLOGLOG
# UNIQUE VISITOR ESTIMATION
# ==========================================================


# ----------------------------------------------------------
# 1. HYPERLOGLOG CLASS
# ----------------------------------------------------------

class HyperLogLog:

    def __init__(self, precision):

        if precision < 4 or precision > 16:
            raise ValueError("Precision must be between 4 and 16.")

        self.precision = precision
        self.register_count = 2 ** precision

        # Each register stores one small integer.
        self.registers = [0] * self.register_count

    # Convert visitor ID into a stable 64-bit hash.
    def hash_value(self, item):

        value = str(item).encode("utf-8")

        hashed = hashlib.sha256(value).digest()

        return int.from_bytes(hashed[:8], byteorder="big")

    # Count leading zero bits in the remaining hash.
    def calculate_rank(self, value):

        remaining_bits = 64 - self.precision

        if value == 0:
            return remaining_bits + 1

        return remaining_bits - value.bit_length() + 1

    # Add one visitor to the sketch.
    def add(self, item):

        hashed = self.hash_value(item)

        # Select the register using the first precision bits.
        index = hashed >> (64 - self.precision)

        # Keep the remaining bits.
        remaining_bits = 64 - self.precision

        remaining_value = hashed & ((1 << remaining_bits) - 1)

        rank = self.calculate_rank(remaining_value)

        # Store the maximum rank for this register.
        self.registers[index] = max(
            self.registers[index],
            rank
        )

    # Estimate the number of unique visitors.
    def estimate(self):

        m = self.register_count

        total = sum(
            2 ** (-register)
            for register in self.registers
        )

        # Alpha correction constant.
        alpha = 0.7213 / (1 + 1.079 / m)

        raw_estimate = alpha * m * m / total

        # Small-range correction.
        zero_registers = self.registers.count(0)

        if raw_estimate <= 2.5 * m and zero_registers > 0:

            estimate = m * math.log(m / zero_registers)

        else:

            estimate = raw_estimate

        return round(estimate)

    # Merge another compatible HyperLogLog sketch.
    def merge(self, other):

        if self.precision != other.precision:
            raise ValueError(
                "Cannot merge sketches with different precision."
            )

        for i in range(self.register_count):

            self.registers[i] = max(
                self.registers[i],
                other.registers[i]
            )

    # Theoretical register storage.
    def memory_bytes(self):

        return self.register_count


# ----------------------------------------------------------
# 2. GENERATE VISITOR DATA
# ----------------------------------------------------------

def generate_visitor_data():

    random_generator = random.Random(42)

    unique_visitors = [
        "visitor_" + str(i)
        for i in range(1, 5001)
    ]

    visitor_events = unique_visitors.copy()

    # Add repeated visits.
    for i in range(15000):

        visitor = random_generator.choice(unique_visitors)

        visitor_events.append(visitor)

    random_generator.shuffle(visitor_events)

    return visitor_events


# ----------------------------------------------------------
# 3. EXACT COUNT USING PYTHON SET
# ----------------------------------------------------------

def exact_unique_count(visitor_events):

    unique_set = set(visitor_events)

    return len(unique_set)


# ----------------------------------------------------------
# 4. TEST DIFFERENT REGISTER SIZES
# ----------------------------------------------------------

def compare_precision(visitor_events, exact_count):

    print("\n3. HYPERLOGLOG ACCURACY COMPARISON")

    print("-" * 75)

    print(
        f"{'Precision':<12}"
        f"{'Registers':<12}"
        f"{'Estimate':<15}"
        f"{'Relative Error':<18}"
        f"{'Memory':<10}"
    )

    print("-" * 75)

    precisions = [4, 5, 6, 8]

    for precision in precisions:

        hll = HyperLogLog(precision)

        for visitor in visitor_events:

            hll.add(visitor)

        estimated_count = hll.estimate()

        error = (
            abs(estimated_count - exact_count)
            / exact_count
        ) * 100

        print(
            f"{precision:<12}"
            f"{hll.register_count:<12}"
            f"{estimated_count:<15}"
            f"{error:.2f}%{'':<13}"
            f"{hll.memory_bytes()} bytes"
        )


# ----------------------------------------------------------
# 5. TEST REPEATED VISITORS
# ----------------------------------------------------------

def test_repeated_visitors():

    print("\n4. REPEATED VISITOR TEST")

    hll = HyperLogLog(precision=8)

    visitors = [
        "visitor_101",
        "visitor_102",
        "visitor_103",
        "visitor_101",
        "visitor_102",
        "visitor_104",
        "visitor_103",
        "visitor_105"
    ]

    for visitor in visitors:

        hll.add(visitor)

    exact_count = len(set(visitors))

    estimated_count = hll.estimate()

    print("Total visitor events:", len(visitors))

    print("Exact unique visitors:", exact_count)

    print("HyperLogLog estimate:", estimated_count)


# ----------------------------------------------------------
# 6. TEST MERGING TWO SKETCHES
# ----------------------------------------------------------

def test_merge():

    print("\n5. HYPERLOGLOG MERGE TEST")

    first_sketch = HyperLogLog(precision=8)

    second_sketch = HyperLogLog(precision=8)

    first_visitors = [
        "visitor_" + str(i)
        for i in range(1, 1001)
    ]

    second_visitors = [
        "visitor_" + str(i)
        for i in range(501, 1501)
    ]

    for visitor in first_visitors:

        first_sketch.add(visitor)

    for visitor in second_visitors:

        second_sketch.add(visitor)

    first_sketch.merge(second_sketch)

    exact_union = len(
        set(first_visitors) | set(second_visitors)
    )

    estimated_union = first_sketch.estimate()

    print("First group visitors:", len(first_visitors))

    print("Second group visitors:", len(second_visitors))

    print("Exact unique visitors after merge:", exact_union)

    print("Estimated unique visitors after merge:", estimated_union)

    print("Compatible sketches merged successfully.")


# ----------------------------------------------------------
# 7. MAIN PROGRAM
# ----------------------------------------------------------

if __name__ == "__main__":

    print("=" * 65)

    print("SMART MARKETPLACE - SESSION 14")

    print("HYPERLOGLOG UNIQUE VISITOR ESTIMATION")

    print("=" * 65)

    # Generate visitor events.
    visitor_events = generate_visitor_data()

    print("\n1. VISITOR DATA")

    print("-" * 45)

    print("Total visitor events:", len(visitor_events))

    # Exact counting.
    exact_count = exact_unique_count(visitor_events)

    print("\n2. EXACT UNIQUE VISITOR COUNT")

    print("-" * 45)

    print("Unique visitors using Python set:", exact_count)

    # HyperLogLog accuracy comparison.
    compare_precision(visitor_events, exact_count)

    # Repeated visitor test.
    test_repeated_visitors()

    # Merge test.
    test_merge()

    print("\n6. MEMORY USAGE EXPLANATION")

    print("-" * 45)

    print("HyperLogLog stores a fixed number of registers.")

    print("Each register is represented here using one byte.")

    print("Memory depends on register count, not visitor count.")

    print("Python sets store individual visitor IDs.")

    print("The displayed HyperLogLog memory is theoretical register storage.")

    print("\n7. CORRECTNESS CHECKS")

    test_sketch = HyperLogLog(precision=8)

    for visitor in visitor_events:

        test_sketch.add(visitor)

    print("All visitor events processed successfully.")

    print("HyperLogLog estimate:", test_sketch.estimate())

    print("Exact unique visitor count:", exact_count)

    print("No visitor IDs are stored individually in the sketch.")

    print("\n" + "=" * 65)

    print("SESSION 14 MODULE COMPLETED")

    print("=" * 65)
