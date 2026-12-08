
import math
import random


# ==========================================================
# SMART MARKETPLACE
# SESSION 20 - DISTANCE METRICS AND PROJECTION HASHING
# ==========================================================


# ----------------------------------------------------------
# 1. EUCLIDEAN DISTANCE
# ----------------------------------------------------------

def euclidean_distance(a, b):

    total = 0

    for i in range(len(a)):
        total += (a[i] - b[i]) ** 2

    return math.sqrt(total)


# ----------------------------------------------------------
# 2. COSINE SIMILARITY
# ----------------------------------------------------------

def cosine_similarity(a, b):

    dot = sum(a[i] * b[i] for i in range(len(a)))

    magnitude_a = math.sqrt(sum(x * x for x in a))

    magnitude_b = math.sqrt(sum(x * x for x in b))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0

    return dot / (magnitude_a * magnitude_b)


# ----------------------------------------------------------
# 3. DOT PRODUCT
# ----------------------------------------------------------

def dot_product(a, b):

    return sum(a[i] * b[i] for i in range(len(a)))


# ----------------------------------------------------------
# 4. MANHATTAN DISTANCE
# ----------------------------------------------------------

def manhattan_distance(a, b):

    return sum(
        abs(a[i] - b[i])
        for i in range(len(a))
    )


# ----------------------------------------------------------
# 5. HAMMING DISTANCE
# ----------------------------------------------------------

def hamming_distance(a, b):

    if len(a) != len(b):
        raise ValueError("Both representations must have equal length.")

    return sum(
        1
        for i in range(len(a))
        if a[i] != b[i]
    )


# ----------------------------------------------------------
# 6. NORMALIZE VECTOR
# ----------------------------------------------------------

def normalize_vector(vector):

    magnitude = math.sqrt(
        sum(value * value for value in vector)
    )

    if magnitude == 0:
        return vector[:]

    return [
        value / magnitude
        for value in vector
    ]


# ----------------------------------------------------------
# 7. DISTANCE METRICS TEST
# ----------------------------------------------------------

def test_distance_metrics():

    print("\n1. DISTANCE AND SIMILARITY METRICS")

    print("-" * 65)

    vector_a = [1, 2, 3]

    vector_b = [2, 3, 4]

    print("Vector A:", vector_a)

    print("Vector B:", vector_b)

    print(
        "Euclidean Distance:",
        round(euclidean_distance(vector_a, vector_b), 4)
    )

    print(
        "Cosine Similarity:",
        round(cosine_similarity(vector_a, vector_b), 4)
    )

    print(
        "Dot Product:",
        dot_product(vector_a, vector_b)
    )

    print(
        "Manhattan Distance:",
        manhattan_distance(vector_a, vector_b)
    )

    binary_a = [1, 0, 1, 1, 0]

    binary_b = [1, 1, 0, 1, 0]

    print("\nBinary A:", binary_a)

    print("Binary B:", binary_b)

    print(
        "Hamming Distance:",
        hamming_distance(binary_a, binary_b)
    )

    assert round(euclidean_distance(vector_a, vector_b), 4) == 1.7321

    assert round(cosine_similarity(vector_a, vector_b), 4) == 0.9926

    assert dot_product(vector_a, vector_b) == 20

    assert manhattan_distance(vector_a, vector_b) == 3

    assert hamming_distance(binary_a, binary_b) == 2

    print("\nAll five metric tests passed.")


# ----------------------------------------------------------
# 8. NORMALIZATION TEST
# ----------------------------------------------------------

def test_normalization():

    print("\n2. VECTOR NORMALIZATION")

    print("-" * 65)

    vector = [3, 4]

    normalized = normalize_vector(vector)

    print("Original vector:", vector)

    print("Normalized vector:", normalized)

    magnitude = math.sqrt(
        sum(x * x for x in normalized)
    )

    print("Normalized magnitude:", round(magnitude, 4))

    assert abs(magnitude - 1.0) < 0.000001

    print("Normalization test passed.")


# ----------------------------------------------------------
# 9. RANDOM HYPERPLANE HASHING
# ----------------------------------------------------------

class RandomHyperplaneLSH:

    def __init__(self, dimension, number_of_bits, seed=42):

        self.dimension = dimension

        self.number_of_bits = number_of_bits

        random_generator = random.Random(seed)

        self.planes = []

        for _ in range(number_of_bits):

            plane = [

                random_generator.gauss(0, 1)

                for _ in range(dimension)
            ]

            self.planes.append(plane)

    def hash_vector(self, vector):

        hash_bits = []

        for plane in self.planes:

            projection = dot_product(vector, plane)

            if projection >= 0:
                hash_bits.append("1")
            else:
                hash_bits.append("0")

        return "".join(hash_bits)


# ----------------------------------------------------------
# 10. HAMMING DISTANCE BETWEEN HASH CODES
# ----------------------------------------------------------

def hash_hamming_distance(code_a, code_b):

    return sum(
        1
        for a, b in zip(code_a, code_b)
        if a != b
    )


# ----------------------------------------------------------
# 11. RANDOM HYPERPLANE HASHING TEST
# ----------------------------------------------------------

def test_random_hyperplane():

    print("\n3. RANDOM HYPERPLANE HASHING")

    print("-" * 65)

    vector_a = [1, 2, 3]

    vector_b = [2, 3, 4]

    vector_c = [-2, -3, -4]

    lsh = RandomHyperplaneLSH(
        dimension=3,
        number_of_bits=8,
        seed=42
    )

    hash_a = lsh.hash_vector(vector_a)

    hash_b = lsh.hash_vector(vector_b)

    hash_c = lsh.hash_vector(vector_c)

    print("Vector A hash:", hash_a)

    print("Vector B hash:", hash_b)

    print("Vector C hash:", hash_c)

    print(
        "A-B hash Hamming distance:",
        hash_hamming_distance(hash_a, hash_b)
    )

    print(
        "A-C hash Hamming distance:",
        hash_hamming_distance(hash_a, hash_c)
    )

    assert len(hash_a) == 8

    assert len(hash_b) == 8

    assert len(hash_c) == 8

    print("\nRandom hyperplane hashing test passed.")


# ----------------------------------------------------------
# 12. P-STABLE HASHING
# ----------------------------------------------------------

class PStableLSH:

    def __init__(self, dimension, number_of_hashes, bucket_width, seed=42):

        self.dimension = dimension

        self.number_of_hashes = number_of_hashes

        self.bucket_width = bucket_width

        random_generator = random.Random(seed)

        self.projections = []

        self.offsets = []

        for _ in range(number_of_hashes):

            projection = [

                random_generator.gauss(0, 1)

                for _ in range(dimension)
            ]

            offset = random_generator.uniform(
                0,
                bucket_width
            )

            self.projections.append(projection)

            self.offsets.append(offset)

    def hash_vector(self, vector):

        hash_values = []

        for projection, offset in zip(
            self.projections,
            self.offsets
        ):

            projected_value = dot_product(
                vector,
                projection
            )

            bucket = math.floor(
                (projected_value + offset) / self.bucket_width
            )

            hash_values.append(bucket)

        return tuple(hash_values)


# ----------------------------------------------------------
# 13. P-STABLE HASHING TEST
# ----------------------------------------------------------

def test_p_stable_hashing():

    print("\n4. P-STABLE HASHING")

    print("-" * 65)

    lsh = PStableLSH(
        dimension=2,
        number_of_hashes=4,
        bucket_width=2.0,
        seed=42
    )

    vector_a = [1, 2]

    vector_b = [1.2, 2.1]

    vector_c = [8, 9]

    hash_a = lsh.hash_vector(vector_a)

    hash_b = lsh.hash_vector(vector_b)

    hash_c = lsh.hash_vector(vector_c)

    print("Vector A:", vector_a, "| Hash:", hash_a)

    print("Vector B:", vector_b, "| Hash:", hash_b)

    print("Vector C:", vector_c, "| Hash:", hash_c)

    assert len(hash_a) == 4

    assert len(hash_b) == 4

    assert len(hash_c) == 4

    print("\nP-stable hashing test passed.")


# ----------------------------------------------------------
# 14. CREATE PRODUCT VECTORS
# ----------------------------------------------------------

def generate_product_vectors(number_of_products, dimension, seed=100):

    random_generator = random.Random(seed)

    products = {}

    for i in range(number_of_products):

        product_id = "Product_" + str(i + 1)

        vector = [

            random_generator.uniform(-1, 1)

            for _ in range(dimension)
        ]

        products[product_id] = normalize_vector(vector)

    return products


# ----------------------------------------------------------
# 15. EXACT TOP-K SEARCH USING COSINE SIMILARITY
# ----------------------------------------------------------

def exact_cosine_search(query, products, top_k):

    results = []

    for product_id, vector in products.items():

        score = cosine_similarity(query, vector)

        results.append((product_id, score))

    results.sort(
        key=lambda item: (-item[1], item[0])
    )

    return results[:top_k]


# ----------------------------------------------------------
# 16. RANDOM HYPERPLANE CANDIDATE SEARCH
# ----------------------------------------------------------

def projection_candidate_search(query, products, lsh):

    query_hash = lsh.hash_vector(query)

    candidates = []

    for product_id, vector in products.items():

        product_hash = lsh.hash_vector(vector)

        if product_hash == query_hash:

            candidates.append(product_id)

    return candidates


# ----------------------------------------------------------
# 17. CANDIDATE RECALL
# ----------------------------------------------------------

def calculate_candidate_recall(exact_results, candidates):

    exact_ids = {

        product_id
        for product_id, score in exact_results
    }

    candidate_ids = set(candidates)

    if len(exact_ids) == 0:
        return 0

    found = exact_ids.intersection(candidate_ids)

    return len(found) / len(exact_ids)


# ----------------------------------------------------------
# 18. PROJECTION SEARCH EXPERIMENT
# ----------------------------------------------------------

def test_projection_candidate_search():

    print("\n5. PROJECTION HASH CANDIDATE SEARCH")

    print("-" * 65)

    dimension = 8

    number_of_products = 200

    products = generate_product_vectors(
        number_of_products,
        dimension
    )

    query = normalize_vector([
        0.5, 0.2, 0.8, 0.1,
        0.4, 0.6, 0.3, 0.9
    ])

    exact_results = exact_cosine_search(
        query,
        products,
        top_k=5
    )

    print("Exact top 5 neighbours:")

    for product_id, score in exact_results:

        print(
            product_id,
            "| Cosine similarity:",
            round(score, 4)
        )

    lsh = RandomHyperplaneLSH(
        dimension=dimension,
        number_of_bits=8,
        seed=42
    )

    candidates = projection_candidate_search(
        query,
        products,
        lsh
    )

    print("\nTotal products:", number_of_products)

    print("Candidate products:", len(candidates))

    print("\nCandidate product IDs:")

    print(candidates)

    recall = calculate_candidate_recall(
        exact_results,
        candidates
    )

    print(
        "\nCandidate Recall@5:",
        round(recall * 100, 2),
        "%"
    )

    print("\nProjection candidate search completed.")

    print(
        "Note: A single hash table may miss exact neighbours."
    )


# ----------------------------------------------------------
# 19. MAIN PROGRAM
# ----------------------------------------------------------

if __name__ == "__main__":

    print("=" * 70)

    print("SMART MARKETPLACE - SESSION 20")

    print("DISTANCE METRICS AND PROJECTION HASHING")

    print("=" * 70)

    test_distance_metrics()

    test_normalization()

    test_random_hyperplane()

    test_p_stable_hashing()

    test_projection_candidate_search()

    print("\n6. CORRECTNESS TESTS")

    print("-" * 65)

    print("Euclidean distance test passed.")

    print("Cosine similarity test passed.")

    print("Dot product test passed.")

    print("Manhattan distance test passed.")

    print("Hamming distance test passed.")

    print("Vector normalization test passed.")

    print("Random hyperplane hashing completed.")

    print("P-stable hashing completed.")

    print("Candidate recall calculated.")

    print("\n" + "=" * 70)

    print("SESSION 20 MODULE COMPLETED")

    print("=" * 70)
