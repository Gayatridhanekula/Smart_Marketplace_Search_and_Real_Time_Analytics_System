
import math
import hashlib


# =====================================================
# SMART MARKETPLACE
# SESSION 13 - BLOOM FILTERS
# CATALOGUE MEMBERSHIP
# =====================================================


# -----------------------------------------------------
# 1. BLOOM FILTER
# -----------------------------------------------------

class BloomFilter:

    def __init__(self, expected_items, false_positive_rate):

        self.expected_items = expected_items
        self.false_positive_rate = false_positive_rate

        # Calculate required bit-array size
        self.size = max(
            1,
            math.ceil(
                -expected_items * math.log(false_positive_rate)
                / (math.log(2) ** 2)
            )
        )

        # Calculate optimal number of hash functions
        self.hash_count = max(
            1,
            round((self.size / expected_items) * math.log(2))
        )

        self.bit_array = [0] * self.size

    def get_positions(self, item):

        positions = []

        for i in range(self.hash_count):

            value = f"{item}_{i}".encode("utf-8")

            digest = hashlib.sha256(value).hexdigest()

            position = int(digest, 16) % self.size

            positions.append(position)

        return positions

    def add(self, item):

        for position in self.get_positions(item):
            self.bit_array[position] = 1

    def contains(self, item):

        for position in self.get_positions(item):

            if self.bit_array[position] == 0:
                return False

        return True

    def memory_bytes(self):

        return math.ceil(self.size / 8)


# -----------------------------------------------------
# 2. COUNTING BLOOM FILTER
# -----------------------------------------------------

class CountingBloomFilter:

    def __init__(self, size, hash_count):

        self.size = size
        self.hash_count = hash_count

        # Counters are used instead of single bits
        self.counters = [0] * size

    def get_positions(self, item):

        positions = []

        for i in range(self.hash_count):

            value = f"{item}_{i}".encode("utf-8")

            digest = hashlib.sha256(value).hexdigest()

            position = int(digest, 16) % self.size

            positions.append(position)

        return positions

    def add(self, item):

        for position in self.get_positions(item):
            self.counters[position] += 1

    def contains(self, item):

        return all(
            self.counters[position] > 0
            for position in self.get_positions(item)
        )

    def remove(self, item):

        positions = self.get_positions(item)

        # Do not delete if the item is not currently present
        if not self.contains(item):
            return False

        for position in positions:
            self.counters[position] -= 1

        return True


# -----------------------------------------------------
# 3. SCALABLE BLOOM FILTER
# -----------------------------------------------------

class ScalableBloomFilter:

    def __init__(self, initial_capacity=3):

        self.initial_capacity = initial_capacity
        self.layers = []

        self.add_layer(initial_capacity)

    def add_layer(self, capacity):

        new_filter = BloomFilter(capacity, 0.05)

        self.layers.append(new_filter)

    def add(self, item):

        current_filter = self.layers[-1]

        # Grow when the current layer reaches capacity
        if current_filter.expected_items <= getattr(
            current_filter, "items_added", 0
        ):

            new_capacity = current_filter.expected_items * 2

            self.add_layer(new_capacity)

            current_filter = self.layers[-1]

        current_filter.add(item)

        current_filter.items_added = (
            getattr(current_filter, "items_added", 0) + 1
        )

    def contains(self, item):

        return any(
            layer.contains(item)
            for layer in self.layers
        )


# -----------------------------------------------------
# 4. CUCKOO FILTER - GUIDED TRACE
# -----------------------------------------------------

def cuckoo_filter_trace():

    print("\nCUCKOO FILTER GUIDED TRACE")
    print("-" * 50)

    # Two buckets, each with two available positions
    buckets = [
        ["A", "B"],
        ["C", None]
    ]

    print("Initial buckets:", buckets)

    # Remove an existing fingerprint
    print("\n1. Delete fingerprint B")

    buckets[0].remove("B")
    buckets[0].append(None)

    print("Buckets after deletion:", buckets)

    # Insert a fingerprint into the available position
    print("\n2. Insert fingerprint D")

    buckets[1][1] = "D"

    print("Buckets after insertion:", buckets)

    # Demonstrate relocation when a bucket is full
    print("\n3. Relocation example")

    buckets = [
        ["A", "B"],
        ["C", "D"]
    ]

    print("Both buckets are full:", buckets)

    # Move one fingerprint to an alternate bucket
    moved_fingerprint = buckets[0].pop()

    buckets[0].append("E")

    buckets[1].remove("D")
    buckets[1].append(moved_fingerprint)

    print("Fingerprint relocated:", moved_fingerprint)
    print("Buckets after relocation:", buckets)

    print("\nCuckoo filter trace completed.")


# -----------------------------------------------------
# 5. MAIN PROGRAM
# -----------------------------------------------------

def main():

    print("=" * 60)
    print("SMART MARKETPLACE - SESSION 13")
    print("BLOOM FILTERS FOR CATALOGUE MEMBERSHIP")
    print("=" * 60)

    # Product IDs already present in the catalogue
    existing_products = [
        f"PRODUCT_{i}" for i in range(1001, 1101)
    ]

    # IDs that are not in the catalogue
    new_products = [
        f"PRODUCT_{i}" for i in range(5000, 6000)
    ]

    # -------------------------------------------------
    # BASIC BLOOM FILTER
    # -------------------------------------------------

    print("\n1. CREATE BLOOM FILTER")
    print("-" * 50)

    bloom = BloomFilter(
        expected_items=100,
        false_positive_rate=0.05
    )

    print("Expected products:", bloom.expected_items)
    print("Bit array size:", bloom.size)
    print("Number of hash functions:", bloom.hash_count)
    print("Approximate bit-array memory:", bloom.memory_bytes(), "bytes")

    # Insert existing products
    for product_id in existing_products:
        bloom.add(product_id)

    print("\n2. INSERT EXISTING PRODUCT IDS")
    print("-" * 50)

    print("Products inserted:", len(existing_products))

    # Check existing IDs
    false_negatives = 0

    for product_id in existing_products:

        if not bloom.contains(product_id):
            false_negatives += 1

    print("False negatives:", false_negatives)

    # Check absent IDs
    print("\n3. TEST NEW PRODUCT IDS")
    print("-" * 50)

    false_positives = 0

    for product_id in new_products:

        if bloom.contains(product_id):
            false_positives += 1

    observed_rate = (
        false_positives / len(new_products)
    )

    print("New product IDs tested:", len(new_products))
    print("False positives:", false_positives)
    print("Observed false-positive rate:", round(observed_rate, 4))
    print("Expected false-positive rate:", 0.05)

    # -------------------------------------------------
    # EXACT DATABASE VERIFICATION
    # -------------------------------------------------

    print("\n4. EXACT DATABASE VERIFICATION")
    print("-" * 50)

    exact_database = set(existing_products)

    test_products = [
        "PRODUCT_1001",
        "PRODUCT_1050",
        "PRODUCT_5000"
    ]

    for product_id in test_products:

        if bloom.contains(product_id):

            print(product_id, "-> Maybe present in Bloom Filter")

            if product_id in exact_database:
                print("Exact database: Product exists")
            else:
                print("Exact database: New product - insert allowed")

        else:

            print(product_id, "-> Definitely not present")

            print("Exact database: New product - insert allowed")

    # -------------------------------------------------
    # SCALABLE BLOOM FILTER
    # -------------------------------------------------

    print("\n5. SCALABLE BLOOM FILTER")
    print("-" * 50)

    scalable = ScalableBloomFilter(initial_capacity=3)

    for i in range(1, 11):

        scalable.add(f"ITEM_{i}")

    print("Items inserted: 10")
    print("Number of filter layers:", len(scalable.layers))

    print("ITEM_5 found:", scalable.contains("ITEM_5"))
    print("ITEM_99 found:", scalable.contains("ITEM_99"))

    # -------------------------------------------------
    # COUNTING BLOOM FILTER
    # -------------------------------------------------

    print("\n6. COUNTING BLOOM FILTER")
    print("-" * 50)

    counting = CountingBloomFilter(
        size=100,
        hash_count=3
    )

    counting.add("PRODUCT_2001")
    counting.add("PRODUCT_2002")

    print(
        "PRODUCT_2001 before deletion:",
        counting.contains("PRODUCT_2001")
    )

    deletion_result = counting.remove("PRODUCT_2001")

    print("Deletion successful:", deletion_result)

    print(
        "PRODUCT_2001 after deletion:",
        counting.contains("PRODUCT_2001")
    )

    print(
        "PRODUCT_2002 still present:",
        counting.contains("PRODUCT_2002")
    )

    # -------------------------------------------------
    # CUCKOO FILTER TRACE
    # -------------------------------------------------

    print("\n7. CUCKOO FILTER OPERATIONS")

    cuckoo_filter_trace()

    # -------------------------------------------------
    # CORRECTNESS TESTS
    # -------------------------------------------------

    print("\n8. CORRECTNESS TESTS")
    print("-" * 50)

    assert false_negatives == 0

    assert all(
        bloom.contains(product_id)
        for product_id in existing_products
    )

    assert scalable.contains("ITEM_5")

    assert not counting.contains("PRODUCT_2001")

    assert counting.contains("PRODUCT_2002")

    print("No false negatives for inserted Bloom filter items.")
    print("Scalable Bloom Filter check passed.")
    print("Counting Bloom Filter deletion check passed.")
    print("Cuckoo Filter guided trace completed.")

    print("\n======================================================")
    print("SESSION 13 MODULE COMPLETED")
    print("======================================================")


if __name__ == "__main__":
    main()
