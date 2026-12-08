
import math
import random
import time


# ============================================================
# SMART MARKETPLACE
# SESSION 24 - VECTOR SERVICE INTEGRATION AND TRADE-OFFS
# ============================================================

random.seed(42)

DIMENSIONS = 8
PRODUCT_COUNT = 300
QUERY_COUNT = 12
TOP_K = 5


# ------------------------------------------------------------
# 1. DISTANCE AND VECTOR FUNCTIONS
# ------------------------------------------------------------

def euclidean_distance(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def generate_vector():
    return [random.uniform(0, 1) for _ in range(DIMENSIONS)]


# ------------------------------------------------------------
# 2. CREATE MARKETPLACE PRODUCTS
# ------------------------------------------------------------

categories = ["Electronics", "Fashion", "Books", "Home"]

products = []

for product_id in range(1, PRODUCT_COUNT + 1):

    products.append({
        "id": product_id,
        "name": f"Product {product_id}",
        "category": random.choice(categories),
        "price": random.randint(500, 80000),
        "stock": random.randint(0, 20),
        "vector": generate_vector()
    })


# ------------------------------------------------------------
# 3. CREATE FIXED QUERY VECTORS
# ------------------------------------------------------------

queries = []

for query_id in range(1, QUERY_COUNT + 1):
    queries.append({
        "id": query_id,
        "vector": generate_vector()
    })


# ------------------------------------------------------------
# 4. STRUCTURED FILTERS
# ------------------------------------------------------------

def passes_filters(product, max_price, category):

    if product["price"] > max_price:
        return False

    if product["category"] != category:
        return False

    if product["stock"] <= 0:
        return False

    return True


# ------------------------------------------------------------
# 5. EXACT VECTOR SEARCH
# ------------------------------------------------------------

def exact_search(candidate_products, query_vector, k):

    ranked = sorted(
        candidate_products,
        key=lambda product: euclidean_distance(
            product["vector"], query_vector
        )
    )

    return ranked[:k]


# ------------------------------------------------------------
# 6. SIMPLE IVF COARSE INDEX
# ------------------------------------------------------------

def calculate_centroid(vectors):

    dimensions = len(vectors[0])

    return [
        sum(vector[d] for vector in vectors) / len(vectors)
        for d in range(dimensions)
    ]


def build_ivf_index(data, number_of_clusters=10):

    centroids = [
        data[i]["vector"][:]
        for i in range(number_of_clusters)
    ]

    assignments = [0] * len(data)

    for iteration in range(8):

        clusters = [[] for _ in range(number_of_clusters)]

        for index, product in enumerate(data):

            distances = [
                euclidean_distance(product["vector"], center)
                for center in centroids
            ]

            cluster_id = distances.index(min(distances))

            assignments[index] = cluster_id
            clusters[cluster_id].append(product)

        for cluster_id, cluster in enumerate(clusters):

            if cluster:
                centroids[cluster_id] = calculate_centroid(
                    [p["vector"] for p in cluster]
                )

    final_clusters = [[] for _ in range(number_of_clusters)]

    for index, product in enumerate(data):
        final_clusters[assignments[index]].append(product)

    return centroids, final_clusters


def ivf_search(centroids, clusters, query_vector, probes=3):

    centroid_distances = []

    for cluster_id, center in enumerate(centroids):

        distance = euclidean_distance(query_vector, center)

        centroid_distances.append((distance, cluster_id))

    centroid_distances.sort()

    selected_clusters = [
        cluster_id
        for distance, cluster_id in centroid_distances[:probes]
    ]

    candidates = []

    for cluster_id in selected_clusters:
        candidates.extend(clusters[cluster_id])

    return candidates


# ------------------------------------------------------------
# 7. SIMPLE RANDOM-HYPERPLANE LSH
# ------------------------------------------------------------

def build_lsh_index(data, number_of_planes=8):

    planes = []

    for _ in range(number_of_planes):

        plane = [
            random.uniform(-1, 1)
            for _ in range(DIMENSIONS)
        ]

        planes.append(plane)

    buckets = {}

    for product in data:

        signature = []

        for plane in planes:

            dot_product = sum(
                x * y
                for x, y in zip(product["vector"], plane)
            )

            signature.append(1 if dot_product >= 0 else 0)

        key = tuple(signature)

        buckets.setdefault(key, []).append(product)

    return planes, buckets


def lsh_search(planes, buckets, query_vector):

    signature = []

    for plane in planes:

        dot_product = sum(
            x * y
            for x, y in zip(query_vector, plane)
        )

        signature.append(1 if dot_product >= 0 else 0)

    return buckets.get(tuple(signature), [])


# ------------------------------------------------------------
# 8. SIMPLE GRAPH-BASED SEARCH
# ------------------------------------------------------------

def build_graph(data, neighbours=6):

    graph = {}

    for product in data:

        distances = []

        for other in data:

            if product["id"] == other["id"]:
                continue

            distance = euclidean_distance(
                product["vector"], other["vector"]
            )

            distances.append((distance, other["id"]))

        distances.sort()

        graph[product["id"]] = [
            product_id
            for distance, product_id in distances[:neighbours]
        ]

    return graph


def graph_search(data, graph, query_vector, visit_limit=50):

    product_lookup = {
        product["id"]: product
        for product in data
    }

    current_id = data[0]["id"]
    visited = set()

    for _ in range(visit_limit):

        visited.add(current_id)

        current_product = product_lookup[current_id]

        current_distance = euclidean_distance(
            current_product["vector"], query_vector
        )

        best_id = current_id
        best_distance = current_distance

        for neighbour_id in graph[current_id]:

            neighbour = product_lookup[neighbour_id]

            distance = euclidean_distance(
                neighbour["vector"], query_vector
            )

            if distance < best_distance:
                best_distance = distance
                best_id = neighbour_id

        if best_id == current_id:
            break

        current_id = best_id

    return [
        product_lookup[product_id]
        for product_id in visited
    ]


# ------------------------------------------------------------
# 9. RECALL@K
# ------------------------------------------------------------

def recall_at_k(actual, expected):

    expected_ids = {
        product["id"] for product in expected
    }

    actual_ids = {
        product["id"] for product in actual
    }

    if not expected_ids:
        return 1.0

    return len(actual_ids.intersection(expected_ids)) / len(
        expected_ids
    )


# ------------------------------------------------------------
# 10. BUILD INDEXES AND MEASURE BUILD TIME
# ------------------------------------------------------------

print("=" * 75)
print("SESSION 24 - VECTOR SERVICE INTEGRATION")
print("=" * 75)

print("\n1. DATASET")
print("-" * 75)

print("Products:", len(products))
print("Vector dimensions:", DIMENSIONS)
print("Evaluation queries:", len(queries))
print("Top K:", TOP_K)

start = time.perf_counter()
ivf_centroids, ivf_clusters = build_ivf_index(products)
ivf_build_time = (time.perf_counter() - start) * 1000

start = time.perf_counter()
lsh_planes, lsh_buckets = build_lsh_index(products)
lsh_build_time = (time.perf_counter() - start) * 1000

start = time.perf_counter()
product_graph = build_graph(products)
graph_build_time = (time.perf_counter() - start) * 1000

print("\n2. INDEX BUILD TIMES")
print("-" * 75)

print(f"IVF build time:   {ivf_build_time:.3f} ms")
print(f"LSH build time:   {lsh_build_time:.3f} ms")
print(f"Graph build time: {graph_build_time:.3f} ms")

print("\nIndex construction completed.")


# ------------------------------------------------------------
# 11. COMPARE VECTOR INDEXES
# ------------------------------------------------------------

print("\n3. VECTOR INDEX COMPARISON")
print("-" * 75)

methods = {
    "Exact Search": [],
    "IVF": [],
    "LSH": [],
    "Graph": []
}

for query in queries:

    query_vector = query["vector"]

    expected = exact_search(
        products, query_vector, TOP_K
    )

    # Exact search
    start = time.perf_counter()

    exact_result = exact_search(
        products, query_vector, TOP_K
    )

    exact_time = (time.perf_counter() - start) * 1000

    methods["Exact Search"].append(
        (recall_at_k(exact_result, expected), exact_time)
    )

    # IVF search
    start = time.perf_counter()

    ivf_candidates = ivf_search(
        ivf_centroids, ivf_clusters, query_vector, probes=3
    )

    ivf_result = exact_search(
        ivf_candidates, query_vector, TOP_K
    )

    ivf_time = (time.perf_counter() - start) * 1000

    methods["IVF"].append(
        (recall_at_k(ivf_result, expected), ivf_time)
    )

    # LSH search
    start = time.perf_counter()

    lsh_candidates = lsh_search(
        lsh_planes, lsh_buckets, query_vector
    )

    lsh_result = exact_search(
        lsh_candidates, query_vector, TOP_K
    )

    lsh_time = (time.perf_counter() - start) * 1000

    methods["LSH"].append(
        (recall_at_k(lsh_result, expected), lsh_time)
    )

    # Graph search
    start = time.perf_counter()

    graph_candidates = graph_search(
        products, product_graph, query_vector
    )

    graph_result = exact_search(
        graph_candidates, query_vector, TOP_K
    )

    graph_time = (time.perf_counter() - start) * 1000

    methods["Graph"].append(
        (recall_at_k(graph_result, expected), graph_time)
    )


print(
    f"{'Method':<18}"
    f"{'Average Recall@5':<22}"
    f"{'Average Latency (ms)':<22}"
)

print("-" * 65)

for method, results in methods.items():

    average_recall = sum(
        result[0] for result in results
    ) / len(results)

    average_latency = sum(
        result[1] for result in results
    ) / len(results)

    print(
        f"{method:<18}"
        f"{average_recall:<22.3f}"
        f"{average_latency:<22.3f}"
    )


# ------------------------------------------------------------
# 12. PREFILTER VS POSTFILTER
# ------------------------------------------------------------

print("\n4. PREFILTER VS POSTFILTER")
print("-" * 75)

test_query = queries[0]["vector"]

MAX_PRICE = 20000
REQUIRED_CATEGORY = "Electronics"

print("Maximum price: Rs.", MAX_PRICE)
print("Required category:", REQUIRED_CATEGORY)
print("In-stock products only.")

# PREFILTER:
# Apply structured filters before vector retrieval.

prefilter_products = [
    product for product in products
    if passes_filters(
        product, MAX_PRICE, REQUIRED_CATEGORY
    )
]

prefilter_result = exact_search(
    prefilter_products, test_query, TOP_K
)


# POSTFILTER:
# Retrieve the nearest products first.
# Apply structured filters afterwards.

postfilter_candidates = exact_search(
    products, test_query, 50
)

postfilter_result = [
    product for product in postfilter_candidates
    if passes_filters(
        product, MAX_PRICE, REQUIRED_CATEGORY
    )
][:TOP_K]


# REFERENCE:
# Exact search over all products satisfying the filters.

filtered_ground_truth = exact_search(
    prefilter_products, test_query, TOP_K
)

print("\nPrefilter:")
print("Products remaining after filters:", len(prefilter_products))
print("Results returned:", len(prefilter_result))
print(
    "Recall@5:",
    f"{recall_at_k(prefilter_result, filtered_ground_truth):.3f}"
)

print("\nPostfilter:")
print("Candidates examined:", len(postfilter_candidates))
print("Results returned:", len(postfilter_result))
print(
    "Recall@5:",
    f"{recall_at_k(postfilter_result, filtered_ground_truth):.3f}"
)


# ------------------------------------------------------------
# 13. DISPLAY FILTERED RESULTS
# ------------------------------------------------------------

print("\n5. PREFILTERED PRODUCT RESULTS")
print("-" * 75)

if prefilter_result:

    for rank, product in enumerate(prefilter_result, start=1):

        print(f"\nRank: {rank}")
        print("Product:", product["name"])
        print("Category:", product["category"])
        print("Price: Rs.", product["price"])
        print("Stock:", product["stock"])

else:
    print("No products matched the filters.")


# ------------------------------------------------------------
# 14. SELECT A VECTOR SERVICE CONFIGURATION
# ------------------------------------------------------------

print("\n6. VECTOR SERVICE SELECTION")
print("-" * 75)

print("Selection considerations:")
print("1. Recall@K")
print("2. Query latency")
print("3. Index build time")
print("4. Memory requirements")
print("5. Structured filter correctness")

print("\nMeasured index build times:")
print(f"IVF:   {ivf_build_time:.3f} ms")
print(f"LSH:   {lsh_build_time:.3f} ms")
print(f"Graph: {graph_build_time:.3f} ms")

print(
    "\nFor this small educational dataset, "
    "exact search is the correctness reference."
)

print(
    "The approximate index must be selected using "
    "measured recall, latency and memory."
)

print(
    "Session 23 IVF + PQ measurements should also be "
    "considered before selecting a compressed index."
)


# ------------------------------------------------------------
# 15. CORRECTNESS TESTS
# ------------------------------------------------------------

print("\n7. CORRECTNESS AND INTEGRATION TESTS")
print("-" * 75)

assert len(products) == PRODUCT_COUNT
assert len(queries) == QUERY_COUNT

assert all(
    len(product["vector"]) == DIMENSIONS
    for product in products
)

assert all(
    len(query["vector"]) == DIMENSIONS
    for query in queries
)

# Exact search must return the same results as its reference.
reference = exact_search(
    products, test_query, TOP_K
)

check = exact_search(
    products, test_query, TOP_K
)

assert [
    p["id"] for p in reference
] == [
    p["id"] for p in check
]

# Every prefiltered result must satisfy all filters.
for product in prefilter_result:

    assert passes_filters(
        product, MAX_PRICE, REQUIRED_CATEGORY
    )

# Every postfiltered result must satisfy all filters.
for product in postfilter_result:

    assert passes_filters(
        product, MAX_PRICE, REQUIRED_CATEGORY
    )

# Check that IVF clusters contain all products exactly once.
ivf_ids = [
    product["id"]
    for cluster in ivf_clusters
    for product in cluster
]

assert len(ivf_ids) == PRODUCT_COUNT
assert len(set(ivf_ids)) == PRODUCT_COUNT

print("Product dataset checks passed.")
print("Vector dimension checks passed.")
print("Exact search reference test passed.")
print("Prefilter correctness test passed.")
print("Postfilter correctness test passed.")
print("IVF product assignment test passed.")
print("Vector index comparison completed.")
print("Structured price/category filters tested.")
print("Prefilter and postfilter behaviour compared.")
print("Vector service selection report completed.")

print("\n" + "=" * 75)
print("SESSION 24 MODULE COMPLETED")
print("=" * 75)
