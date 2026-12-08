
import random
import math
import time
import heapq


# ==========================================================
# SMART MARKETPLACE
# SESSION 22 - GRAPH INDEXES AND DISK-BASED ANN
# ==========================================================


# ----------------------------------------------------------
# 1. EUCLIDEAN DISTANCE
# ----------------------------------------------------------

def distance(a, b):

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
# 3. EXACT SEARCH
# ----------------------------------------------------------

def exact_search(query, products, k):

    results = []

    for product_id, vector in products.items():

        results.append(
            (
                distance(query, vector),
                product_id
            )
        )

    results.sort()

    return [
        (product_id, dist)
        for dist, product_id in results[:k]
    ]


# ----------------------------------------------------------
# 4. RECALL AT K
# ----------------------------------------------------------

def recall_at_k(exact_results, approximate_results):

    exact_ids = {
        product_id
        for product_id, dist in exact_results
    }

    approximate_ids = {
        product_id
        for product_id, dist in approximate_results
    }

    if not exact_ids:
        return 1.0

    return len(
        exact_ids.intersection(approximate_ids)
    ) / len(exact_ids)


# ----------------------------------------------------------
# 5. HNSW NODE
# ----------------------------------------------------------

class HNSWNode:

    def __init__(self, product_id, vector, level):

        self.product_id = product_id

        self.vector = vector

        self.level = level

        self.neighbors = [
            [] for _ in range(level + 1)
        ]


# ----------------------------------------------------------
# 6. HNSW GRAPH INDEX
# ----------------------------------------------------------

class HNSWIndex:

    def __init__(self, max_neighbors=8, seed=42):

        self.max_neighbors = max_neighbors

        self.nodes = {}

        self.entry_point = None

        self.max_level = -1

        self.rng = random.Random(seed)

    def random_level(self):

        level = 0

        while self.rng.random() < 0.5 and level < 5:

            level += 1

        return level

    def greedy_search(self, query, current, level):

        changed = True

        while changed:

            changed = False

            current_distance = distance(
                query,
                self.nodes[current].vector
            )

            for neighbor in self.nodes[current].neighbors[level]:

                neighbor_distance = distance(
                    query,
                    self.nodes[neighbor].vector
                )

                if neighbor_distance < current_distance:

                    current = neighbor

                    current_distance = neighbor_distance

                    changed = True

        return current

    def search_layer(self, query, entry, ef, level):

        visited = set()

        candidate_heap = []

        best_heap = []

        entry_distance = distance(
            query,
            self.nodes[entry].vector
        )

        heapq.heappush(
            candidate_heap,
            (entry_distance, entry)
        )

        heapq.heappush(
            best_heap,
            (-entry_distance, entry)
        )

        visited.add(entry)

        while candidate_heap:

            current_distance, current = heapq.heappop(
                candidate_heap
            )

            worst_distance = -best_heap[0][0]

            if (
                len(best_heap) >= ef
                and current_distance > worst_distance
            ):

                break

            for neighbor in self.nodes[current].neighbors[level]:

                if neighbor in visited:
                    continue

                visited.add(neighbor)

                neighbor_distance = distance(
                    query,
                    self.nodes[neighbor].vector
                )

                worst_distance = -best_heap[0][0]

                if (
                    len(best_heap) < ef
                    or neighbor_distance < worst_distance
                ):

                    heapq.heappush(
                        candidate_heap,
                        (neighbor_distance, neighbor)
                    )

                    heapq.heappush(
                        best_heap,
                        (-neighbor_distance, neighbor)
                    )

                    if len(best_heap) > ef:

                        heapq.heappop(best_heap)

        return [
            (product_id, -negative_distance)
            for negative_distance, product_id
            in sorted(
                best_heap,
                key=lambda item: -item[0]
            )
        ]

    def connect(self, first, second, level):

        if second not in self.nodes[first].neighbors[level]:

            self.nodes[first].neighbors[level].append(second)

        if first not in self.nodes[second].neighbors[level]:

            self.nodes[second].neighbors[level].append(first)

        # Keep at most M nearest neighbours.

        for product_id in (first, second):

            neighbors = self.nodes[product_id].neighbors[level]

            neighbors.sort(
                key=lambda neighbor: distance(
                    self.nodes[product_id].vector,
                    self.nodes[neighbor].vector
                )
            )

            self.nodes[product_id].neighbors[level] = (
                neighbors[:self.max_neighbors]
            )

    def insert(self, product_id, vector):

        level = self.random_level()

        new_node = HNSWNode(
            product_id,
            vector,
            level
        )

        self.nodes[product_id] = new_node

        if self.entry_point is None:

            self.entry_point = product_id

            self.max_level = level

            return

        current = self.entry_point

        # Descend from the highest graph layer.

        for current_level in range(
            self.max_level,
            level,
            -1
        ):

            current = self.greedy_search(
                vector,
                current,
                current_level
            )

        # Search and connect at each available level.

        for current_level in range(
            min(level, self.max_level),
            -1,
            -1
        ):

            candidates = self.search_layer(
                vector,
                current,
                self.max_neighbors * 2,
                current_level
            )

            candidates.sort(
                key=lambda item: (
                    item[1],
                    item[0]
                )
            )

            selected = candidates[:self.max_neighbors]

            for neighbor, dist in selected:

                self.connect(
                    product_id,
                    neighbor,
                    current_level
                )

            if selected:

                current = selected[0][0]

        if level > self.max_level:

            self.entry_point = product_id

            self.max_level = level

    def build(self, products):

        for product_id, vector in products.items():

            self.insert(
                product_id,
                vector
            )

    def search(self, query, k, ef_search=20):

        if self.entry_point is None:

            return []

        current = self.entry_point

        # Greedy navigation through upper layers.

        for level in range(
            self.max_level,
            0,
            -1
        ):

            current = self.greedy_search(
                query,
                current,
                level
            )

        # Explore the bottom layer with ef_search.

        candidates = self.search_layer(
            query,
            current,
            max(k, ef_search),
            0
        )

        candidates.sort(
            key=lambda item: (
                item[1],
                item[0]
            )
        )

        return candidates[:k]


# ----------------------------------------------------------
# 7. HNSW SEARCH EFFORT EXPERIMENT
# ----------------------------------------------------------

def hnsw_experiment():

    print("\n1. HNSW GRAPH INDEX EXPERIMENT")

    print("-" * 85)

    products = generate_products(
        500,
        8
    )

    rng = random.Random(100)

    query = [
        rng.uniform(-1, 1)
        for _ in range(8)
    ]

    k = 5

    exact_results = exact_search(
        query,
        products,
        k
    )

    index = HNSWIndex(
        max_neighbors=8
    )

    start = time.perf_counter()

    index.build(products)

    build_time = (
        time.perf_counter() - start
    ) * 1000

    print("Products indexed:", len(index.nodes))

    print("Graph maximum level:", index.max_level)

    print("Build time:", round(build_time, 3), "ms")

    print("\nSearch effort comparison:")

    print(
        f"{'ef_search':<15}"
        f"{'Recall@5':<15}"
        f"{'Latency ms':<15}"
    )

    print("-" * 45)

    for ef in [5, 10, 20, 40, 80]:

        start = time.perf_counter()

        results = index.search(
            query,
            k,
            ef_search=ef
        )

        elapsed = (
            time.perf_counter() - start
        ) * 1000

        recall = recall_at_k(
            exact_results,
            results
        )

        print(
            f"{ef:<15}"
            f"{recall:<15.2f}"
            f"{elapsed:<15.3f}"
        )

    print("\nHNSW search-effort experiment completed.")


# ----------------------------------------------------------
# 8. HNSW GRAPH LAYER INSPECTION
# ----------------------------------------------------------

def inspect_hnsw_layers():

    print("\n2. HNSW LAYER INSPECTION")

    print("-" * 65)

    products = generate_products(
        30,
        4
    )

    index = HNSWIndex(
        max_neighbors=4
    )

    index.build(products)

    print("Entry point:", index.entry_point)

    print("Maximum level:", index.max_level)

    for level in range(index.max_level + 1):

        nodes_at_level = []

        for product_id, node in index.nodes.items():

            if node.level >= level:

                nodes_at_level.append(product_id)

        print(
            "Layer",
            level,
            "| Nodes:",
            len(nodes_at_level)
        )

    print("\nHNSW layered graph inspection completed.")


# ----------------------------------------------------------
# 9. NSG CANDIDATE NAVIGATION DEMONSTRATION
# ----------------------------------------------------------

def nsg_navigation_demo():

    print("\n3. NSG CANDIDATE NAVIGATION DEMONSTRATION")

    print("-" * 65)

    # Small illustrative graph.
    # Each node stores its neighbouring node IDs.

    graph = {

        0: [1, 2],

        1: [0, 3, 4],

        2: [0, 4, 5],

        3: [1, 6],

        4: [1, 2, 6],

        5: [2, 6],

        6: [3, 4, 5]
    }

    vectors = {

        0: [0, 0],

        1: [1, 1],

        2: [2, 0],

        3: [3, 3],

        4: [3, 1],

        5: [4, 0],

        6: [5, 2]
    }

    query = [3.5, 1.0]

    current = 0

    visited = set()

    print("Starting node:", current)

    for step in range(10):

        visited.add(current)

        current_distance = distance(
            query,
            vectors[current]
        )

        print(
            "Step",
            step + 1,
            "| Current node:",
            current,
            "| Distance:",
            round(current_distance, 3)
        )

        best_node = current

        best_distance = current_distance

        for neighbor in graph[current]:

            neighbor_distance = distance(
                query,
                vectors[neighbor]
            )

            if neighbor_distance < best_distance:

                best_node = neighbor

                best_distance = neighbor_distance

        if best_node == current:

            print("No closer neighbour found.")

            break

        current = best_node

    print("\nVisited nodes:", sorted(visited))

    print("Final candidate node:", current)

    print("NSG-style navigation trace completed.")

    print(
        "Note: This is a guided greedy graph trace, "
        "not a complete NSG implementation."
    )


# ----------------------------------------------------------
# 10. DISKANN DISK-READ DEMONSTRATION
# ----------------------------------------------------------

def diskann_demo():

    print("\n4. DISKANN DISK-BASED SEARCH DEMONSTRATION")

    print("-" * 75)

    rng = random.Random(42)

    number_of_products = 100

    dimension = 4

    block_size = 10

    products = generate_products(
        number_of_products,
        dimension
    )

    # Simulate product vectors stored in disk blocks.

    disk_blocks = {}

    for product_number, item in enumerate(products.items()):

        product_id, vector = item

        block_id = product_number // block_size

        if block_id not in disk_blocks:

            disk_blocks[block_id] = []

        disk_blocks[block_id].append(
            (product_id, vector)
        )

    query = [
        rng.uniform(-1, 1)
        for _ in range(dimension)
    ]

    # Exact in-memory answer for verification.

    exact_results = exact_search(
        query,
        products,
        5
    )

    # Demonstrate a simplified block-selection strategy.
    # This is an educational I/O trace, not DiskANN itself.

    block_centers = {}

    for block_id, entries in disk_blocks.items():

        center = []

        for axis in range(dimension):

            center.append(
                sum(
                    vector[axis]
                    for product_id, vector in entries
                ) / len(entries)
            )

        block_centers[block_id] = center

    ranked_blocks = sorted(
        block_centers.items(),
        key=lambda item: distance(
            query,
            item[1]
        )
    )

    # Read the nearest three blocks.

    selected_blocks = ranked_blocks[:3]

    disk_reads = 0

    candidates = []

    for block_id, center in selected_blocks:

        disk_reads += 1

        print(
            "Reading disk block:",
            block_id
        )

        candidates.extend(
            disk_blocks[block_id]
        )

    approximate_results = []

    for product_id, vector in candidates:

        approximate_results.append(
            (
                product_id,
                distance(query, vector)
            )
        )

    approximate_results.sort(
        key=lambda item: (
            item[1],
            item[0]
        )
    )

    approximate_results = approximate_results[:5]

    recall = recall_at_k(
        exact_results,
        approximate_results
    )

    print("\nTotal products:", number_of_products)

    print("Total disk blocks:", len(disk_blocks))

    print("Products per block:", block_size)

    print("Disk block reads:", disk_reads)

    print("Candidates examined:", len(candidates))

    print("Recall@5:", round(recall, 2))

    print("\nDisk-based storage experiment completed.")

    print(
        "Note: This is a simplified disk-block simulation, "
        "not a full DiskANN index."
    )


# ----------------------------------------------------------
# 11. GRAPH MEMORY ESTIMATE
# ----------------------------------------------------------

def graph_memory_experiment():

    print("\n5. GRAPH MEMORY ESTIMATE")

    print("-" * 65)

    products = generate_products(
        200,
        8
    )

    index = HNSWIndex(
        max_neighbors=8
    )

    index.build(products)

    vector_values = sum(
        len(node.vector)
        for node in index.nodes.values()
    )

    graph_edges = sum(
        len(neighbors)
        for node in index.nodes.values()
        for neighbors in node.neighbors
    )

    # Approximate storage units, not actual Python memory.

    vector_bytes = vector_values * 8

    edge_bytes = graph_edges * 8

    total_bytes = vector_bytes + edge_bytes

    print("Number of products:", len(index.nodes))

    print("Vector values:", vector_values)

    print("Graph connections:", graph_edges)

    print("Estimated vector storage:", vector_bytes, "bytes")

    print("Estimated graph storage:", edge_bytes, "bytes")

    print("Estimated total:", total_bytes, "bytes")

    print(
        "Note: This estimate excludes Python object overhead."
    )


# ----------------------------------------------------------
# 12. MAIN PROGRAM
# ----------------------------------------------------------

if __name__ == "__main__":

    print("=" * 75)

    print("SMART MARKETPLACE")

    print("SESSION 22 - GRAPH INDEXES AND DISK-BASED ANN")

    print("=" * 75)

    hnsw_experiment()

    inspect_hnsw_layers()

    nsg_navigation_demo()

    diskann_demo()

    graph_memory_experiment()

    print("\n6. CORRECTNESS AND EXPERIMENT CHECKS")

    print("-" * 65)

    print("HNSW graph construction completed.")

    print("HNSW layered graph inspected.")

    print("Different search effort settings tested.")

    print("Recall@K compared with exact search.")

    print("NSG candidate navigation trace completed.")

    print("Disk-based block read experiment completed.")

    print("Graph memory estimates calculated.")

    print("\n" + "=" * 75)

    print("SESSION 22 MODULE COMPLETED")

    print("=" * 75)
