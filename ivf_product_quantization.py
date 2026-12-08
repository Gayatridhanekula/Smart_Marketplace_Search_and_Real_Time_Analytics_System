
import random
import math
import time


# ==========================================================
# SMART MARKETPLACE
# SESSION 23 - INVERTED FILES AND VECTOR QUANTIZATION
# ==========================================================


# ----------------------------------------------------------
# 1. DISTANCE
# ----------------------------------------------------------

def euclidean_distance(a, b):

    return math.sqrt(
        sum(
            (a[i] - b[i]) ** 2
            for i in range(len(a))
        )
    )


# ----------------------------------------------------------
# 2. GENERATE PRODUCT VECTORS
# ----------------------------------------------------------

def generate_products(count, dimension, seed=42):

    rng = random.Random(seed)

    products = {}

    for i in range(count):

        product_id = "Product_" + str(i + 1)

        vector = [
            rng.uniform(-1, 1)
            for _ in range(dimension)
        ]

        products[product_id] = vector

    return products


# ----------------------------------------------------------
# 3. K-MEANS CLUSTERING
# ----------------------------------------------------------

def kmeans(data, number_of_clusters, iterations=15, seed=42):

    rng = random.Random(seed)

    if not data:
        raise ValueError("Training data cannot be empty.")

    if number_of_clusters < 1:
        raise ValueError("Number of clusters must be positive.")

    if number_of_clusters > len(data):
        raise ValueError("Clusters cannot exceed training samples.")

    centers = [
        list(point)
        for point in rng.sample(data, number_of_clusters)
    ]

    for iteration in range(iterations):

        clusters = [
            [] for _ in range(number_of_clusters)
        ]

        # Assign each point to its nearest center.

        for point in data:

            distances = [
                euclidean_distance(point, center)
                for center in centers
            ]

            closest = distances.index(min(distances))

            clusters[closest].append(point)

        # Calculate new cluster centers.

        new_centers = []

        for cluster_id, cluster in enumerate(clusters):

            if not cluster:

                new_centers.append(
                    list(centers[cluster_id])
                )

                continue

            dimension = len(cluster[0])

            new_center = []

            for axis in range(dimension):

                average = sum(
                    point[axis]
                    for point in cluster
                ) / len(cluster)

                new_center.append(average)

            new_centers.append(new_center)

        centers = new_centers

    return centers


# ----------------------------------------------------------
# 4. EXACT SEARCH
# ----------------------------------------------------------

def exact_search(query, products, k):

    results = []

    for product_id, vector in products.items():

        results.append(
            (
                product_id,
                euclidean_distance(query, vector)
            )
        )

    results.sort(
        key=lambda item: (item[1], item[0])
    )

    return results[:k]


# ----------------------------------------------------------
# 5. RECALL AT K
# ----------------------------------------------------------

def recall_at_k(exact_results, approximate_results):

    exact_ids = {
        product_id
        for product_id, distance in exact_results
    }

    approximate_ids = {
        product_id
        for product_id, distance in approximate_results
    }

    if not exact_ids:
        return 1.0

    return (
        len(exact_ids.intersection(approximate_ids))
        / len(exact_ids)
    )


# ----------------------------------------------------------
# 6. INVERTED FILE INDEX - IVF
# ----------------------------------------------------------

class IVFIndex:

    def __init__(self, number_of_clusters=8):

        self.number_of_clusters = number_of_clusters

        self.centers = []

        self.inverted_lists = {}

        self.dimension = 0

    def build(self, products):

        if not products:
            raise ValueError("Products cannot be empty.")

        vectors = list(products.values())

        self.dimension = len(vectors[0])

        self.centers = kmeans(
            vectors,
            self.number_of_clusters,
            seed=42
        )

        self.inverted_lists = {
            i: []
            for i in range(self.number_of_clusters)
        }

        # Assign products to their nearest cluster.

        for product_id, vector in products.items():

            distances = [
                euclidean_distance(vector, center)
                for center in self.centers
            ]

            cluster_id = distances.index(min(distances))

            self.inverted_lists[cluster_id].append(
                (product_id, vector)
            )

    def search(self, query, k, probes=1):

        if not self.centers:
            return []

        probes = max(
            1,
            min(probes, self.number_of_clusters)
        )

        # Find nearest coarse clusters.

        cluster_distances = []

        for cluster_id, center in enumerate(self.centers):

            cluster_distances.append(
                (
                    euclidean_distance(query, center),
                    cluster_id
                )
            )

        cluster_distances.sort()

        selected_clusters = [
            cluster_id
            for distance_value, cluster_id
            in cluster_distances[:probes]
        ]

        candidates = []

        for cluster_id in selected_clusters:

            candidates.extend(
                self.inverted_lists[cluster_id]
            )

        results = []

        for product_id, vector in candidates:

            results.append(
                (
                    product_id,
                    euclidean_distance(query, vector)
                )
            )

        results.sort(
            key=lambda item: (item[1], item[0])
        )

        return results[:k]


# ----------------------------------------------------------
# 7. PRODUCT QUANTIZATION - PQ
# ----------------------------------------------------------

class ProductQuantizer:

    def __init__(
        self,
        number_of_subspaces=4,
        codebook_size=8
    ):

        self.number_of_subspaces = number_of_subspaces

        self.codebook_size = codebook_size

        self.codebooks = []

        self.subspace_dimension = 0

        self.dimension = 0

        self.codes = {}

    def train(self, training_vectors):

        if not training_vectors:
            raise ValueError("Training vectors cannot be empty.")

        self.dimension = len(training_vectors[0])

        if self.dimension % self.number_of_subspaces != 0:

            raise ValueError(
                "Dimension must be divisible by number of subspaces."
            )

        if self.codebook_size > len(training_vectors):

            raise ValueError(
                "Codebook size cannot exceed training vector count."
            )

        self.subspace_dimension = (
            self.dimension // self.number_of_subspaces
        )

        self.codebooks = []

        # Train one codebook for every subspace.

        for subspace in range(self.number_of_subspaces):

            start = (
                subspace * self.subspace_dimension
            )

            end = start + self.subspace_dimension

            subspace_vectors = [
                vector[start:end]
                for vector in training_vectors
            ]

            codebook = kmeans(
                subspace_vectors,
                self.codebook_size,
                seed=100 + subspace
            )

            self.codebooks.append(codebook)

    def encode(self, vector):

        codes = []

        for subspace in range(self.number_of_subspaces):

            start = (
                subspace * self.subspace_dimension
            )

            end = start + self.subspace_dimension

            part = vector[start:end]

            codebook = self.codebooks[subspace]

            distances = [
                euclidean_distance(part, center)
                for center in codebook
            ]

            code = distances.index(min(distances))

            codes.append(code)

        return codes

    def decode(self, codes):

        reconstructed = []

        for subspace, code in enumerate(codes):

            reconstructed.extend(
                self.codebooks[subspace][code]
            )

        return reconstructed

    def encode_products(self, products):

        self.codes = {}

        for product_id, vector in products.items():

            self.codes[product_id] = self.encode(vector)

    def approximate_search(self, query, k):

        # Asymmetric distance computation:
        # compare the original query against PQ codewords.

        lookup_tables = []

        for subspace in range(self.number_of_subspaces):

            start = (
                subspace * self.subspace_dimension
            )

            end = start + self.subspace_dimension

            query_part = query[start:end]

            table = [
                euclidean_distance(query_part, center) ** 2
                for center in self.codebooks[subspace]
            ]

            lookup_tables.append(table)

        results = []

        for product_id, codes in self.codes.items():

            squared_distance = 0

            for subspace, code in enumerate(codes):

                squared_distance += (
                    lookup_tables[subspace][code]
                )

            results.append(
                (
                    product_id,
                    math.sqrt(squared_distance)
                )
            )

        results.sort(
            key=lambda item: (item[1], item[0])
        )

        return results[:k]


# ----------------------------------------------------------
# 8. IVF + PQ INDEX
# ----------------------------------------------------------

class IVFPQIndex:

    def __init__(
        self,
        number_of_clusters=8,
        number_of_subspaces=4,
        codebook_size=8
    ):

        self.ivf = IVFIndex(number_of_clusters)

        self.pq = ProductQuantizer(
            number_of_subspaces,
            codebook_size
        )

        self.products = {}

        self.codes = {}

    def build(self, training_products):

        self.products = training_products

        self.ivf.build(training_products)

        vectors = list(training_products.values())

        self.pq.train(vectors)

        self.codes = {}

        for product_id, vector in training_products.items():

            self.codes[product_id] = self.pq.encode(vector)

    def search(self, query, k, probes=2):

        # Select coarse IVF clusters.

        cluster_distances = []

        for cluster_id, center in enumerate(self.ivf.centers):

            cluster_distances.append(
                (
                    euclidean_distance(query, center),
                    cluster_id
                )
            )

        cluster_distances.sort()

        selected_clusters = {
            cluster_id
            for dist, cluster_id
            in cluster_distances[:probes]
        }

        # Create PQ distance lookup tables.

        lookup_tables = []

        for subspace in range(self.pq.number_of_subspaces):

            start = (
                subspace * self.pq.subspace_dimension
            )

            end = start + self.pq.subspace_dimension

            query_part = query[start:end]

            table = [
                euclidean_distance(query_part, center) ** 2
                for center in self.pq.codebooks[subspace]
            ]

            lookup_tables.append(table)

        results = []

        # Search only products in selected IVF clusters.

        for cluster_id in selected_clusters:

            for product_id, vector in self.ivf.inverted_lists[cluster_id]:

                codes = self.codes[product_id]

                squared_distance = 0

                for subspace, code in enumerate(codes):

                    squared_distance += (
                        lookup_tables[subspace][code]
                    )

                results.append(
                    (
                        product_id,
                        math.sqrt(squared_distance)
                    )
                )

        results.sort(
            key=lambda item: (item[1], item[0])
        )

        return results[:k]


# ----------------------------------------------------------
# 9. QUANTIZATION RECONSTRUCTION ERROR
# ----------------------------------------------------------

def reconstruction_error(products, quantizer):

    errors = []

    for product_id, vector in products.items():

        codes = quantizer.encode(vector)

        reconstructed = quantizer.decode(codes)

        error = euclidean_distance(
            vector,
            reconstructed
        )

        errors.append(error)

    return sum(errors) / len(errors)


# ----------------------------------------------------------
# 10. IVF PROBE EXPERIMENT
# ----------------------------------------------------------

def ivf_experiment(training_products, evaluation_queries):

    print("\n1. INVERTED FILE INDEX - IVF EXPERIMENT")

    print("-" * 80)

    index = IVFIndex(
        number_of_clusters=8
    )

    start = time.perf_counter()

    index.build(training_products)

    build_time = (
        time.perf_counter() - start
    ) * 1000

    print("Products indexed:", len(training_products))

    print("Clusters created:", len(index.centers))

    print("Build time:", round(build_time, 3), "ms")

    print("\nProbe comparison:")

    print(
        f"{'Probes':<12}"
        f"{'Recall@5':<15}"
        f"{'Latency ms':<15}"
    )

    print("-" * 45)

    for probes in [1, 2, 4, 8]:

        recalls = []

        start = time.perf_counter()

        for query in evaluation_queries:

            exact = exact_search(
                query,
                training_products,
                5
            )

            approximate = index.search(
                query,
                5,
                probes
            )

            recalls.append(
                recall_at_k(exact, approximate)
            )

        elapsed = (
            time.perf_counter() - start
        ) * 1000

        average_recall = sum(recalls) / len(recalls)

        print(
            f"{probes:<12}"
            f"{average_recall:<15.2f}"
            f"{elapsed:<15.3f}"
        )

    print("\nIVF experiment completed.")


# ----------------------------------------------------------
# 11. PRODUCT QUANTIZATION EXPERIMENT
# ----------------------------------------------------------

def pq_experiment(training_products, evaluation_queries):

    print("\n2. PRODUCT QUANTIZATION - PQ EXPERIMENT")

    print("-" * 85)

    training_vectors = list(
        training_products.values()
    )

    print(
        f"{'Codebook':<12}"
        f"{'Subspaces':<12}"
        f"{'Memory bytes':<15}"
        f"{'Error':<15}"
        f"{'Recall@5':<15}"
    )

    print("-" * 85)

    for codebook_size in [4, 8, 16]:

        quantizer = ProductQuantizer(
            number_of_subspaces=4,
            codebook_size=codebook_size
        )

        quantizer.train(training_vectors)

        quantizer.encode_products(
            training_products
        )

        error = reconstruction_error(
            training_products,
            quantizer
        )

        recalls = []

        for query in evaluation_queries:

            exact = exact_search(
                query,
                training_products,
                5
            )

            approximate = quantizer.approximate_search(
                query,
                5
            )

            recalls.append(
                recall_at_k(exact, approximate)
            )

        average_recall = sum(recalls) / len(recalls)

        # Each subspace code is stored in approximately
        # ceil(log2(codebook_size)) bits.

        bits_per_code = math.ceil(
            math.log2(codebook_size)
        )

        memory_bytes = math.ceil(
            len(training_products)
            * quantizer.number_of_subspaces
            * bits_per_code / 8
        )

        print(
            f"{codebook_size:<12}"
            f"{4:<12}"
            f"{memory_bytes:<15}"
            f"{error:<15.4f}"
            f"{average_recall:<15.2f}"
        )

    print("\nPQ experiment completed.")


# ----------------------------------------------------------
# 12. IVF + PQ EXPERIMENT
# ----------------------------------------------------------

def ivf_pq_experiment(training_products, evaluation_queries):

    print("\n3. IVF + PQ COMBINED EXPERIMENT")

    print("-" * 85)

    index = IVFPQIndex(
        number_of_clusters=8,
        number_of_subspaces=4,
        codebook_size=8
    )

    start = time.perf_counter()

    index.build(training_products)

    build_time = (
        time.perf_counter() - start
    ) * 1000

    print("Combined index build time:", round(build_time, 3), "ms")

    print("\nProbe comparison:")

    print(
        f"{'Probes':<12}"
        f"{'Recall@5':<15}"
        f"{'Latency ms':<15}"
    )

    print("-" * 45)

    for probes in [1, 2, 4, 8]:

        recalls = []

        start = time.perf_counter()

        for query in evaluation_queries:

            exact = exact_search(
                query,
                training_products,
                5
            )

            approximate = index.search(
                query,
                5,
                probes
            )

            recalls.append(
                recall_at_k(exact, approximate)
            )

        elapsed = (
            time.perf_counter() - start
        ) * 1000

        average_recall = sum(recalls) / len(recalls)

        print(
            f"{probes:<12}"
            f"{average_recall:<15.2f}"
            f"{elapsed:<15.3f}"
        )

    print("\nIVF + PQ experiment completed.")


# ----------------------------------------------------------
# 13. OPQ CONCEPT DEMONSTRATION
# ----------------------------------------------------------

def opq_demo():

    print("\n4. OPQ - OPTIMIZED PRODUCT QUANTIZATION")

    print("-" * 70)

    vector = [
        0.8, 0.2,
        0.7, 0.3,
        0.1, 0.9,
        0.2, 0.8
    ]

    print("Original vector:")

    print(vector)

    # Demonstrate a coordinate permutation.
    # A full OPQ system learns a rotation matrix.

    permutation = [
        0, 4, 1, 5,
        2, 6, 3, 7
    ]

    transformed = [
        vector[i]
        for i in permutation
    ]

    print("\nReordered vector for illustration:")

    print(transformed)

    print("\nOPQ concept checks:")

    print("Coordinate transformation demonstrated.")

    print("A learned rotation can improve PQ reconstruction.")

    print(
        "Note: This is an OPQ concept trace, "
        "not a trained OPQ rotation."
    )


# ----------------------------------------------------------
# 14. RESIDUAL QUANTIZATION DEMONSTRATION
# ----------------------------------------------------------

def residual_quantization_demo():

    print("\n5. RESIDUAL QUANTIZATION DEMONSTRATION")

    print("-" * 70)

    original = [
        0.9, 0.7,
        0.4, 0.8
    ]

    first_approximation = [
        0.8, 0.6,
        0.5, 0.7
    ]

    residual = [
        original[i] - first_approximation[i]
        for i in range(len(original))
    ]

    second_approximation = [
        0.1, 0.1,
        -0.1, 0.1
    ]

    final_reconstruction = [
        first_approximation[i]
        + second_approximation[i]
        for i in range(len(original))
    ]

    initial_error = euclidean_distance(
        original,
        first_approximation
    )

    final_error = euclidean_distance(
        original,
        final_reconstruction
    )

    print("Original vector:", original)

    print("First approximation:", first_approximation)

    print("Residual:", residual)

    print("Second approximation:", second_approximation)

    print("Final reconstruction:", final_reconstruction)

    print("\nInitial reconstruction error:", round(initial_error, 4))

    print("Final reconstruction error:", round(final_error, 4))

    print("\nResidual quantization concept demonstrated.")


# ----------------------------------------------------------
# 15. MAIN PROGRAM
# ----------------------------------------------------------

if __name__ == "__main__":

    print("=" * 75)

    print("SMART MARKETPLACE")

    print("SESSION 23 - INVERTED FILES AND VECTOR QUANTIZATION")

    print("=" * 75)

    # Use separate training vectors and evaluation queries.

    training_products = generate_products(
        400,
        8,
        seed=42
    )

    evaluation_data = generate_products(
        10,
        8,
        seed=999
    )

    evaluation_queries = list(
        evaluation_data.values()
    )

    print("\nTRAINING DATA")

    print("Training products:", len(training_products))

    print("Vector dimension: 8")

    print("Evaluation queries:", len(evaluation_queries))

    ivf_experiment(
        training_products,
        evaluation_queries
    )

    pq_experiment(
        training_products,
        evaluation_queries
    )

    ivf_pq_experiment(
        training_products,
        evaluation_queries
    )

    opq_demo()

    residual_quantization_demo()

    print("\n6. CORRECTNESS AND EXPERIMENT CHECKS")

    print("-" * 70)

    print("IVF cluster construction completed.")

    print("Different IVF probe settings tested.")

    print("PQ codebooks trained on training vectors.")

    print("PQ reconstruction errors calculated.")

    print("PQ approximate search compared with exact search.")

    print("IVF + PQ combined retrieval tested.")

    print("OPQ transformation concept demonstrated.")

    print("Residual quantization error trace completed.")

    print("Evaluation queries kept separate from training vectors.")

    print("\n" + "=" * 75)

    print("SESSION 23 MODULE COMPLETED")

    print("=" * 75)
