
import random
import math
import time


# ==========================================================
# SMART MARKETPLACE
# SESSION 19 - DIMENSIONALITY AND EXACT VECTOR RETRIEVAL
# ==========================================================


# ----------------------------------------------------------
# 1. EUCLIDEAN DISTANCE
# ----------------------------------------------------------

def euclidean_distance(vector_a, vector_b):

    total = 0

    for i in range(len(vector_a)):

        difference = vector_a[i] - vector_b[i]

        total += difference ** 2

    return math.sqrt(total)


# ----------------------------------------------------------
# 2. EXHAUSTIVE TOP-K SEARCH
# ----------------------------------------------------------

def exhaustive_search(query_vector, products, top_k):

    results = []

    comparisons = 0

    for product_id, product_vector in products.items():

        distance = euclidean_distance(
            query_vector,
            product_vector
        )

        comparisons += 1

        results.append(
            (product_id, distance)
        )

    # Sort products by ascending distance.
    results.sort(
        key=lambda item: (item[1], item[0])
    )

    return results[:top_k], comparisons


# ----------------------------------------------------------
# 3. MANUAL SMALL VECTOR EXAMPLE
# ----------------------------------------------------------

def test_manual_example():

    print("\n1. MANUAL VECTOR EXAMPLE")

    print("-" * 65)

    query = [0, 0]

    products = {

        "Product A": [1, 0],

        "Product B": [2, 0],

        "Product C": [0, 3],

        "Product D": [1, 1]
    }

    print("Query vector:", query)

    print("\nProduct vectors and distances:")

    for product_id, vector in products.items():

        distance = euclidean_distance(
            query,
            vector
        )

        print(
            product_id,
            "| Vector:",
            vector,
            "| Distance:",
            f"{distance:.3f}"
        )

    top_results, comparisons = exhaustive_search(
        query,
        products,
        top_k=3
    )

    print("\nTop 3 nearest products:")

    for rank, (product_id, distance) in enumerate(
        top_results,
        start=1
    ):

        print(
            rank,
            product_id,
            "| Distance:",
            f"{distance:.3f}"
        )

    # Expected order calculated manually:
    # A = 1
    # D = sqrt(2)
    # B = 2
    # C = 3

    expected_order = [
        "Product A",
        "Product D",
        "Product B"
    ]

    actual_order = [
        product_id
        for product_id, distance in top_results
    ]

    assert actual_order == expected_order

    print("\nManual top-K verification passed.")

    print("Distance comparisons:", comparisons)


# ----------------------------------------------------------
# 4. GENERATE FIXED RANDOM VECTORS
# ----------------------------------------------------------

def generate_vectors(number_of_products, dimension, seed):

    random_generator = random.Random(seed)

    products = {}

    for i in range(number_of_products):

        product_id = "Product_" + str(i + 1)

        vector = [

            random_generator.uniform(-1, 1)

            for _ in range(dimension)
        ]

        products[product_id] = vector

    return products


# ----------------------------------------------------------
# 5. GENERATE QUERY VECTOR
# ----------------------------------------------------------

def generate_query(dimension, seed):

    random_generator = random.Random(seed)

    query = [

        random_generator.uniform(-1, 1)

        for _ in range(dimension)
    ]

    return query


# ----------------------------------------------------------
# 6. DIMENSIONALITY EXPERIMENT
# ----------------------------------------------------------

def test_different_dimensions():

    print("\n2. DIFFERENT VECTOR DIMENSIONS")

    print("-" * 85)

    print(
        f"{'Dimension':<15}"
        f"{'Products':<15}"
        f"{'Top-K':<15}"
        f"{'Comparisons':<15}"
        f"{'Time (ms)':<15}"
    )

    print("-" * 85)

    dimensions = [2, 8, 16, 32, 64]

    number_of_products = 500

    for dimension in dimensions:

        products = generate_vectors(
            number_of_products,
            dimension,
            seed=42
        )

        query = generate_query(
            dimension,
            seed=100
        )

        start_time = time.perf_counter()

        results, comparisons = exhaustive_search(
            query,
            products,
            top_k=5
        )

        end_time = time.perf_counter()

        execution_time = (
            end_time - start_time
        ) * 1000

        print(
            f"{dimension:<15}"
            f"{number_of_products:<15}"
            f"{len(results):<15}"
            f"{comparisons:<15}"
            f"{execution_time:<15.3f}"
        )

    print("\nAll dimension experiments completed.")


# ----------------------------------------------------------
# 7. CATALOGUE SIZE EXPERIMENT
# ----------------------------------------------------------

def test_catalogue_sizes():

    print("\n3. DIFFERENT CATALOGUE SIZES")

    print("-" * 85)

    print(
        f"{'Products':<15}"
        f"{'Dimension':<15}"
        f"{'Top-K':<15}"
        f"{'Comparisons':<15}"
        f"{'Time (ms)':<15}"
    )

    print("-" * 85)

    catalogue_sizes = [100, 500, 1000, 2000]

    dimension = 16

    query = generate_query(
        dimension,
        seed=100
    )

    for size in catalogue_sizes:

        products = generate_vectors(
            size,
            dimension,
            seed=42
        )

        start_time = time.perf_counter()

        results, comparisons = exhaustive_search(
            query,
            products,
            top_k=5
        )

        end_time = time.perf_counter()

        execution_time = (
            end_time - start_time
        ) * 1000

        print(
            f"{size:<15}"
            f"{dimension:<15}"
            f"{len(results):<15}"
            f"{comparisons:<15}"
            f"{execution_time:<15.3f}"
        )

    print("\nAll catalogue size experiments completed.")


# ----------------------------------------------------------
# 8. DISTANCE CONCENTRATION EXPERIMENT
# ----------------------------------------------------------

def test_distance_concentration():

    print("\n4. DISTANCE BEHAVIOUR WITH DIMENSION")

    print("-" * 75)

    print(
        f"{'Dimension':<15}"
        f"{'Minimum':<15}"
        f"{'Maximum':<15}"
        f"{'Average':<15}"
    )

    print("-" * 75)

    dimensions = [2, 8, 16, 32, 64]

    for dimension in dimensions:

        products = generate_vectors(
            300,
            dimension,
            seed=42
        )

        query = generate_query(
            dimension,
            seed=100
        )

        distances = []

        for vector in products.values():

            distance = euclidean_distance(
                query,
                vector
            )

            distances.append(distance)

        minimum = min(distances)

        maximum = max(distances)

        average = sum(distances) / len(distances)

        print(
            f"{dimension:<15}"
            f"{minimum:<15.3f}"
            f"{maximum:<15.3f}"
            f"{average:<15.3f}"
        )

    print("\nDistance behaviour experiment completed.")


# ----------------------------------------------------------
# 9. TOP-K NEIGHBOUR VERIFICATION
# ----------------------------------------------------------

def test_neighbour_correctness():

    print("\n5. EXACT NEIGHBOUR VERIFICATION")

    print("-" * 65)

    query = [1, 1]

    products = {

        "Mobile": [1.1, 1.1],

        "Laptop": [2, 2],

        "Tablet": [1.2, 1.2],

        "Camera": [5, 5],

        "Watch": [1.5, 1.5]
    }

    results, comparisons = exhaustive_search(
        query,
        products,
        top_k=3
    )

    print("Query vector:", query)

    print("\nNearest products:")

    for rank, (product_id, distance) in enumerate(
        results,
        start=1
    ):

        print(
            "Rank:",
            rank,
            "| Product:",
            product_id,
            "| Distance:",
            f"{distance:.3f}"
        )

    expected = [
        "Mobile",
        "Tablet",
        "Watch"
    ]

    actual = [
        product_id
        for product_id, distance in results
    ]

    assert actual == expected

    assert comparisons == len(products)

    print("\nExact neighbour verification passed.")


# ----------------------------------------------------------
# 10. FILTER CONSISTENCY TEST
# ----------------------------------------------------------

def test_category_filter():

    print("\n6. CATEGORY FILTER CONSISTENCY")

    print("-" * 65)

    query = [1, 1]

    products = {

        "Mobile": [1.1, 1.1],

        "Laptop": [1.5, 1.5],

        "Camera": [1.01, 1.01],

        "Headphones": [1.2, 1.2]
    }

    categories = {

        "Mobile": "Electronics",

        "Laptop": "Electronics",

        "Camera": "Photography",

        "Headphones": "Electronics"
    }

    selected_category = "Electronics"

    filtered_products = {

        product_id: vector

        for product_id, vector in products.items()

        if categories[product_id] == selected_category
    }

    results, comparisons = exhaustive_search(
        query,
        filtered_products,
        top_k=3
    )

    print("Selected category:", selected_category)

    print("Products before filtering:", len(products))

    print("Products after filtering:", len(filtered_products))

    print("\nFiltered search results:")

    for product_id, distance in results:

        print(
            product_id,
            "| Distance:",
            f"{distance:.3f}"
        )

    assert len(results) == 3

    assert all(
        categories[product_id] == selected_category
        for product_id, distance in results
    )

    print("\nCategory filter test passed.")


# ----------------------------------------------------------
# 11. MAIN PROGRAM
# ----------------------------------------------------------

if __name__ == "__main__":

    print("=" * 70)

    print("SMART MARKETPLACE - SESSION 19")

    print("DIMENSIONALITY AND EXACT VECTOR RETRIEVAL")

    print("=" * 70)

    # Small manually calculated example.
    test_manual_example()

    # Different dimensions.
    test_different_dimensions()

    # Different catalogue sizes.
    test_catalogue_sizes()

    # Distance concentration.
    test_distance_concentration()

    # Exact neighbour verification.
    test_neighbour_correctness()

    # Consistent category filtering.
    test_category_filter()

    # Final checks.
    print("\n7. CORRECTNESS TESTS")

    print("-" * 65)

    print("Manual Euclidean distance calculation passed.")

    print("Exact top-K retrieval verified.")

    print("Different vector dimensions tested.")

    print("Different catalogue sizes tested.")

    print("Distance behaviour experiment completed.")

    print("Category filters applied consistently.")

    print("Exact neighbour ground truth established.")

    print("\n" + "=" * 70)

    print("SESSION 19 MODULE COMPLETED")

    print("=" * 70)
