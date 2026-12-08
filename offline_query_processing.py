
import math


# =====================================================
# SMART MARKETPLACE
# SESSION 12 - OFFLINE QUERY PROCESSING
# MO'S ALGORITHM AND SQUARE ROOT DECOMPOSITION
# =====================================================


# -----------------------------------------------------
# 1. NAIVE RANGE DISTINCT QUERY
# -----------------------------------------------------

def naive_distinct_query(data, left, right):
    """
    Counts distinct elements between left and right.
    Time complexity: O(n) per query in the worst case.
    """

    return len(set(data[left:right + 1]))


# -----------------------------------------------------
# 2. MO'S ALGORITHM
# -----------------------------------------------------

def mo_algorithm(data, queries):

    n = len(data)
    block_size = max(1, int(math.sqrt(n)))

    # Sort queries according to blocks
    sorted_queries = sorted(
        enumerate(queries),
        key=lambda item: (
            item[1][0] // block_size,
            item[1][1]
        )
    )

    frequency = {}
    current_distinct = 0

    current_left = 0
    current_right = -1

    answers = [0] * len(queries)
    pointer_movements = 0

    def add(value):
        nonlocal current_distinct

        frequency[value] = frequency.get(value, 0) + 1

        if frequency[value] == 1:
            current_distinct += 1

    def remove(value):
        nonlocal current_distinct

        frequency[value] -= 1

        if frequency[value] == 0:
            current_distinct -= 1

    # Process each query
    for index, (left, right) in sorted_queries:

        while current_left > left:
            current_left -= 1
            add(data[current_left])
            pointer_movements += 1

        while current_right < right:
            current_right += 1
            add(data[current_right])
            pointer_movements += 1

        while current_left < left:
            remove(data[current_left])
            current_left += 1
            pointer_movements += 1

        while current_right > right:
            remove(data[current_right])
            current_right -= 1
            pointer_movements += 1

        answers[index] = current_distinct

    return answers, pointer_movements


# -----------------------------------------------------
# 3. SQUARE ROOT DECOMPOSITION
# -----------------------------------------------------

def square_root_query(data, queries):

    n = len(data)
    block_size = max(1, int(math.sqrt(n)))

    answers = []

    for left, right in queries:

        distinct_values = set()

        current = left

        while current <= right:

            # If a complete block fits inside the range
            if current % block_size == 0 and current + block_size - 1 <= right:

                block_end = current + block_size

                for i in range(current, block_end):
                    distinct_values.add(data[i])

                current = block_end

            else:
                distinct_values.add(data[current])
                current += 1

        answers.append(len(distinct_values))

    return answers


# -----------------------------------------------------
# 4. MAIN PROGRAM
# -----------------------------------------------------

def main():

    print("=" * 60)
    print("SMART MARKETPLACE - SESSION 12")
    print("OFFLINE QUERY PROCESSING")
    print("=" * 60)

    # Sample marketplace product category IDs
    data = [
        1, 2, 1, 3, 2,
        4, 3, 1, 5, 4,
        2, 5, 3, 1, 4
    ]

    print("\nPRODUCT CATEGORY DATA")
    print("-" * 40)
    print(data)

    # Queries use zero-based indexing
    queries = [
        (0, 4),
        (2, 7),
        (0, 9),
        (5, 10),
        (8, 14)
    ]

    print("\n1. RANGE QUERIES")
    print("-" * 40)

    for i, (left, right) in enumerate(queries, start=1):
        print(
            f"Query {i}: Index {left} to {right} "
            f"-> {data[left:right + 1]}"
        )

    # Naive method
    print("\n2. NAIVE RANGE DISTINCT RESULTS")
    print("-" * 40)

    naive_answers = []

    for left, right in queries:
        answer = naive_distinct_query(data, left, right)
        naive_answers.append(answer)

    for i, answer in enumerate(naive_answers, start=1):
        print(f"Query {i}: {answer} distinct categories")

    # Mo's Algorithm
    print("\n3. MO'S ALGORITHM RESULTS")
    print("-" * 40)

    mo_answers, movements = mo_algorithm(data, queries)

    for i, answer in enumerate(mo_answers, start=1):
        print(f"Query {i}: {answer} distinct categories")

    print("Total pointer movements:", movements)

    # Square-root decomposition
    print("\n4. SQUARE ROOT DECOMPOSITION RESULTS")
    print("-" * 40)

    sqrt_answers = square_root_query(data, queries)

    for i, answer in enumerate(sqrt_answers, start=1):
        print(f"Query {i}: {answer} distinct categories")

    # Compare results
    print("\n5. CORRECTNESS COMPARISON")
    print("-" * 40)

    print("Naive results:", naive_answers)
    print("Mo's results:", mo_answers)
    print("Square-root results:", sqrt_answers)

    assert naive_answers == mo_answers
    assert naive_answers == sqrt_answers

    print("\nAll three methods produced identical results.")
    print("All correctness tests passed successfully.")

    # Complexity
    print("\n6. TIME COMPLEXITY")
    print("-" * 40)

    print("Naive method:")
    print("O(N) per query in the worst case.")

    print("\nMo's Algorithm:")
    print("Approximately O((N + Q) * sqrt(N)) for this ordering.")

    print("\nSquare-root decomposition:")
    print("This implementation scans each requested range,")
    print("using blocks to organize the traversal.")

    print("\n======================================================")
    print("SESSION 12 MODULE COMPLETED")
    print("======================================================")


if __name__ == "__main__":
    main()
