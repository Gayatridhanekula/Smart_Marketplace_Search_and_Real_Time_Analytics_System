
import random


# ==========================================
# SMART MARKETPLACE
# MODULE 2 - RANGE QUERIES
# FENWICK TREE AND LAZY SEGMENT TREE
# ==========================================


# 1. FENWICK TREE

class FenwickTree:

    def __init__(self, data):
        self.n = len(data)
        self.tree = [0] * (self.n + 1)

        for index, value in enumerate(data):
            self.update(index, value)

    def update(self, index, value):
        index += 1

        while index <= self.n:
            self.tree[index] += value
            index += index & -index

    def prefix_sum(self, index):
        result = 0
        index += 1

        while index > 0:
            result += self.tree[index]
            index -= index & -index

        return result

    def range_sum(self, left, right):

        if left < 0 or right > self.n or left > right:
            raise ValueError("Invalid range")

        if left == right:
            return 0

        return self.prefix_sum(right - 1) - (
            self.prefix_sum(left - 1) if left > 0 else 0
        )


# 2. LAZY SEGMENT TREE

class LazySegmentTree:

    def __init__(self, data):
        self.n = len(data)
        self.tree = [0] * (4 * max(1, self.n))
        self.lazy = [0] * (4 * max(1, self.n))

        if self.n > 0:
            self.build(1, 0, self.n, data)

    def build(self, node, start, end, data):

        if end - start == 1:
            self.tree[node] = data[start]
            return

        mid = (start + end) // 2

        self.build(node * 2, start, mid, data)
        self.build(node * 2 + 1, mid, end, data)

        self.tree[node] = (
            self.tree[node * 2] +
            self.tree[node * 2 + 1]
        )

    def apply(self, node, start, end, value):
        self.tree[node] += (end - start) * value
        self.lazy[node] += value

    def push(self, node, start, end):

        if self.lazy[node] == 0 or end - start == 1:
            return

        mid = (start + end) // 2
        value = self.lazy[node]

        self.apply(node * 2, start, mid, value)
        self.apply(node * 2 + 1, mid, end, value)

        self.lazy[node] = 0

    def range_add(self, left, right, value):

        if left < 0 or right > self.n or left > right:
            raise ValueError("Invalid range")

        if left == right:
            return

        self._range_add(1, 0, self.n, left, right, value)

    def _range_add(self, node, start, end, left, right, value):

        if right <= start or end <= left:
            return

        if left <= start and end <= right:
            self.apply(node, start, end, value)
            return

        self.push(node, start, end)

        mid = (start + end) // 2

        self._range_add(
            node * 2, start, mid,
            left, right, value
        )

        self._range_add(
            node * 2 + 1, mid, end,
            left, right, value
        )

        self.tree[node] = (
            self.tree[node * 2] +
            self.tree[node * 2 + 1]
        )

    def range_sum(self, left, right):

        if left < 0 or right > self.n or left > right:
            raise ValueError("Invalid range")

        if left == right:
            return 0

        return self._range_sum(1, 0, self.n, left, right)

    def _range_sum(self, node, start, end, left, right):

        if right <= start or end <= left:
            return 0

        if left <= start and end <= right:
            return self.tree[node]

        self.push(node, start, end)

        mid = (start + end) // 2

        return (
            self._range_sum(
                node * 2, start, mid, left, right
            )
            +
            self._range_sum(
                node * 2 + 1, mid, end, left, right
            )
        )


# 3. MARKETPLACE INVENTORY EXAMPLE

def main():

    print("=" * 55)
    print("SMART MARKETPLACE - RANGE QUERY SYSTEM")
    print("=" * 55)

    inventory = [10, 20, 30, 40, 50]

    print("\nInitial product inventory:")
    print(inventory)

    # Fenwick Tree

    print("\n1. FENWICK TREE")

    fenwick = FenwickTree(inventory)

    print("Stock total of products 1 to 3:",
          fenwick.range_sum(0, 3))

    fenwick.update(1, 5)

    print("Added 5 units to product 2.")

    print("Updated stock total of products 1 to 3:",
          fenwick.range_sum(0, 3))

    # Lazy Segment Tree

    print("\n2. LAZY SEGMENT TREE")

    segment = LazySegmentTree(inventory)

    print("Initial stock total:",
          segment.range_sum(0, 5))

    segment.range_add(1, 4, 10)

    print("Added 10 units to products 2, 3 and 4.")

    print("Updated stock total:",
          segment.range_sum(0, 5))

    print("Stock total of products 2 to 4:",
          segment.range_sum(1, 4))

    # Randomized correctness testing

    print("\n3. RANDOMIZED CORRECTNESS TEST")

    random.seed(42)

    test_data = [
        random.randint(1, 100) for _ in range(20)
    ]

    naive = test_data.copy()

    fenwick_test = FenwickTree(test_data)
    segment_test = LazySegmentTree(test_data)

    for _ in range(100):

        left = random.randint(0, len(naive))
        right = random.randint(left, len(naive))

        if random.choice([True, False]):

            value = random.randint(1, 20)

            for i in range(left, right):
                naive[i] += value
                fenwick_test.update(i, value)

            segment_test.range_add(left, right, value)

        else:

            expected = sum(naive[left:right])

            fenwick_result = fenwick_test.range_sum(
                left, right
            )

            segment_result = segment_test.range_sum(
                left, right
            )

            assert fenwick_result == expected
            assert segment_result == expected

    print("Randomized tests completed successfully.")
    print("Fenwick Tree and Segment Tree checks passed.")

    # Complexity

    print("\n4. COMPLEXITY")

    print("Fenwick Tree:")
    print("Point Update: O(log n)")
    print("Range Sum: O(log n)")

    print("\nLazy Segment Tree:")
    print("Range Add: O(log n)")
    print("Range Sum: O(log n)")

    print("\n" + "=" * 55)
    print("RANGE QUERY MODULE COMPLETED")
    print("=" * 55)


if __name__ == "__main__":
    main()
