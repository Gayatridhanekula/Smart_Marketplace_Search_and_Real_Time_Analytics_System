
import random
import math
import time


# ==========================================================
# SMART MARKETPLACE
# SESSION 21 - KD TREES AND BALL TREES
# ==========================================================


# ----------------------------------------------------------
# 1. EUCLIDEAN DISTANCE
# ----------------------------------------------------------

def euclidean_distance(a, b):

    return math.sqrt(
        sum(
            (a[i] - b[i]) ** 2
            for i in range(len(a))
        )
    )


# ----------------------------------------------------------
# 2. GENERATE FIXED PRODUCT VECTORS
# ----------------------------------------------------------

def generate_products(number_of_products, dimension, seed=42):

    rng = random.Random(seed)

    products = {}

    for i in range(number_of_products):

        product_id = "Product_" + str(i + 1)

        vector = [
            rng.uniform(-1, 1)
            for _ in range(dimension)
        ]

        products[product_id] = vector

    return products


# ----------------------------------------------------------
# 3. EXHAUSTIVE EXACT SEARCH
# ----------------------------------------------------------

def exhaustive_search(query, products, k):

    results = []

    distance_calculations = 0

    for product_id, vector in products.items():

        distance = euclidean_distance(query, vector)

        distance_calculations += 1

        results.append((product_id, distance))

    results.sort(
        key=lambda item: (item[1], item[0])
    )

    return results[:k], distance_calculations


# ----------------------------------------------------------
# 4. KD TREE NODE
# ----------------------------------------------------------

class KDNode:

    def __init__(self, point, axis):

        self.point = point

        self.axis = axis

        self.left = None

        self.right = None


# ----------------------------------------------------------
# 5. KD TREE
# ----------------------------------------------------------

class KDTree:

    def __init__(self, products):

        self.dimension = len(
            next(iter(products.values()))
        )

        points = list(products.items())

        self.root = self.build_tree(points, 0)

    def build_tree(self, points, depth):

        if not points:
            return None

        axis = depth % self.dimension

        points.sort(
            key=lambda item: (
                item[1][axis],
                item[0]
            )
        )

        middle = len(points) // 2

        node = KDNode(
            points[middle],
            axis
        )

        node.left = self.build_tree(
            points[:middle],
            depth + 1
        )

        node.right = self.build_tree(
            points[middle + 1:],
            depth + 1
        )

        return node

    def search(self, query, k):

        best = []

        nodes_examined = 0

        distance_calculations = 0

        def add_candidate(point):

            nonlocal distance_calculations

            product_id, vector = point

            distance = euclidean_distance(
                query,
                vector
            )

            distance_calculations += 1

            best.append(
                (product_id, distance)
            )

            best.sort(
                key=lambda item: (item[1], item[0])
            )

            if len(best) > k:
                best.pop()

        def visit(node):

            nonlocal nodes_examined

            if node is None:
                return

            nodes_examined += 1

            product_id, vector = node.point

            add_candidate(node.point)

            axis = node.axis

            difference = query[axis] - vector[axis]

            if difference <= 0:

                near_branch = node.left

                far_branch = node.right

            else:

                near_branch = node.right

                far_branch = node.left

            visit(near_branch)

            # Check whether the far branch could contain
            # a closer product.

            if (
                len(best) < k
                or abs(difference) <= best[-1][1]
            ):

                visit(far_branch)

        visit(self.root)

        return (
            best,
            nodes_examined,
            distance_calculations
        )


# ----------------------------------------------------------
# 6. BALL TREE NODE
# ----------------------------------------------------------

class BallNode:

    def __init__(self, points, center, radius):

        self.points = points

        self.center = center

        self.radius = radius

        self.left = None

        self.right = None


# ----------------------------------------------------------
# 7. CALCULATE CENTER OF A GROUP OF VECTORS
# ----------------------------------------------------------

def calculate_center(points):

    dimension = len(points[0][1])

    center = []

    for axis in range(dimension):

        average = sum(
            vector[axis]
            for product_id, vector in points
        ) / len(points)

        center.append(average)

    return center


# ----------------------------------------------------------
# 8. BALL TREE
# ----------------------------------------------------------

class BallTree:

    def __init__(self, products, leaf_size=8):

        self.leaf_size = leaf_size

        points = list(products.items())

        self.root = self.build_tree(points)

    def build_tree(self, points):

        if not points:
            return None

        center = calculate_center(points)

        radius = max(
            euclidean_distance(center, vector)
            for product_id, vector in points
        )

        node = BallNode(
            points,
            center,
            radius
        )

        if len(points) <= self.leaf_size:
            return node

        dimension = len(center)

        spreads = []

        for axis in range(dimension):

            values = [
                vector[axis]
                for product_id, vector in points
            ]

            spreads.append(
                max(values) - min(values)
            )

        split_axis = spreads.index(max(spreads))

        points.sort(
            key=lambda item: (
                item[1][split_axis],
                item[0]
            )
        )

        middle = len(points) // 2

        left_points = points[:middle]

        right_points = points[middle:]

        node.points = None

        node.left = self.build_tree(left_points)

        node.right = self.build_tree(right_points)

        return node

    def search(self, query, k):

        best = []

        nodes_examined = 0

        distance_calculations = 0

        def add_candidate(product_id, vector):

            nonlocal distance_calculations

            distance = euclidean_distance(
                query,
                vector
            )

            distance_calculations += 1

            best.append(
                (product_id, distance)
            )

            best.sort(
                key=lambda item: (item[1], item[0])
            )

            if len(best) > k:
                best.pop()

        def visit(node):

            nonlocal nodes_examined
            nonlocal distance_calculations

            if node is None:
                return

            nodes_examined += 1

            center_distance = euclidean_distance(
                query,
                node.center
            )

            distance_calculations += 1

            lower_bound = max(
                0,
                center_distance - node.radius
            )

            # Skip this ball if it cannot contain
            # a better neighbour.

            if (
                len(best) == k
                and lower_bound > best[-1][1]
            ):

                return

            # Leaf node: examine individual products.

            if node.points is not None:

                for product_id, vector in node.points:

                    add_candidate(
                        product_id,
                        vector
                    )

                return

            # Calculate lower bounds for child balls.

            children = []

            if node.left is not None:

                left_distance = euclidean_distance(
                    query,
                    node.left.center
                )

                distance_calculations += 1

                left_bound = max(
                    0,
                    left_distance - node.left.radius
                )

                children.append(
                    (left_bound, node.left)
                )

            if node.right is not None:

                right_distance = euclidean_distance(
                    query,
                    node.right.center
                )

                distance_calculations += 1

                right_bound = max(
                    0,
                    right_distance - node.right.radius
                )

                children.append(
                    (right_bound, node.right)
                )

            # Visit the closest child first.

            children.sort(
                key=lambda item: item[0]
            )

            for bound, child in children:

                if (
                    len(best) < k
                    or bound <= best[-1][1]
                ):

                    visit(child)

        visit(self.root)

        return (
            best,
            nodes_examined,
            distance_calculations
        )


# ----------------------------------------------------------
# 9. VERIFY RESULTS
# ----------------------------------------------------------

def verify_results(exact_results, tree_results):

    exact_ids = [
        product_id
        for product_id, distance in exact_results
    ]

    tree_ids = [
        product_id
        for product_id, distance in tree_results
    ]

    return exact_ids == tree_ids


# ----------------------------------------------------------
# 10. SMALL KD TREE TEST
# ----------------------------------------------------------

def test_small_kd_tree():

    print("\n1. SMALL KD TREE EXAMPLE")

    print("-" * 65)

    products = {

        "A": [1, 1],

        "B": [2, 2],

        "C": [5, 5],

        "D": [1, 2],

        "E": [4, 4]
    }

    query = [1, 1]

    tree = KDTree(products)

    results, nodes, distances = tree.search(
        query,
        k=3
    )

    print("Query:", query)

    print("\nNearest products:")

    for product_id, distance in results:

        print(
            product_id,
            "| Distance:",
            round(distance, 4)
        )

    print("\nNodes examined:", nodes)

    print("Distance calculations:", distances)

    exact, exact_count = exhaustive_search(
        query,
        products,
        k=3
    )

    assert verify_results(exact, results)

    print("\nKD Tree matches exhaustive search.")

    print("Small KD Tree test passed.")


# ----------------------------------------------------------
# 11. COMPARE ALL SEARCH METHODS
# ----------------------------------------------------------

def compare_search_methods(dimension, number_of_products):

    products = generate_products(
        number_of_products,
        dimension,
        seed=42
    )

    rng = random.Random(100)

    query = [
        rng.uniform(-1, 1)
        for _ in range(dimension)
    ]

    k = 5

    # Exact exhaustive search

    start = time.perf_counter()

    exact_results, exact_distances = exhaustive_search(
        query,
        products,
        k
    )

    exact_time = (
        time.perf_counter() - start
    ) * 1000

    # Build KD Tree

    start = time.perf_counter()

    kd_tree = KDTree(products)

    kd_build_time = (
        time.perf_counter() - start
    ) * 1000

    # Search KD Tree

    start = time.perf_counter()

    kd_results, kd_nodes, kd_distances = kd_tree.search(
        query,
        k
    )

    kd_search_time = (
        time.perf_counter() - start
    ) * 1000

    # Build Ball Tree

    start = time.perf_counter()

    ball_tree = BallTree(
        products,
        leaf_size=8
    )

    ball_build_time = (
        time.perf_counter() - start
    ) * 1000

    # Search Ball Tree

    start = time.perf_counter()

    ball_results, ball_nodes, ball_distances = ball_tree.search(
        query,
        k
    )

    ball_search_time = (
        time.perf_counter() - start
    ) * 1000

    return {

        "dimension": dimension,

        "products": number_of_products,

        "exact_time": exact_time,

        "exact_distances": exact_distances,

        "kd_build": kd_build_time,

        "kd_time": kd_search_time,

        "kd_nodes": kd_nodes,

        "kd_distances": kd_distances,

        "kd_correct": verify_results(
            exact_results,
            kd_results
        ),

        "ball_build": ball_build_time,

        "ball_time": ball_search_time,

        "ball_nodes": ball_nodes,

        "ball_distances": ball_distances,

        "ball_correct": verify_results(
            exact_results,
            ball_results
        )
    }


# ----------------------------------------------------------
# 12. DIMENSION EXPERIMENT
# ----------------------------------------------------------

def test_different_dimensions():

    print("\n2. KD TREE AND BALL TREE - DIMENSION EXPERIMENT")

    print("-" * 100)

    dimensions = [2, 4, 8, 16, 32]

    number_of_products = 500

    print(
        f"{'Dim':<7}"
        f"{'Method':<12}"
        f"{'Build ms':<12}"
        f"{'Search ms':<13}"
        f"{'Nodes':<10}"
        f"{'Distances':<12}"
        f"{'Exact?':<10}"
    )

    print("-" * 100)

    for dimension in dimensions:

        result = compare_search_methods(
            dimension,
            number_of_products
        )

        print(
            f"{dimension:<7}"
            f"{'Exhaustive':<12}"
            f"{'-':<12}"
            f"{result['exact_time']:<13.3f}"
            f"{result['products']:<10}"
            f"{result['exact_distances']:<12}"
            f"{'Yes':<10}"
        )

        print(
            f"{dimension:<7}"
            f"{'KD Tree':<12}"
            f"{result['kd_build']:<12.3f}"
            f"{result['kd_time']:<13.3f}"
            f"{result['kd_nodes']:<10}"
            f"{result['kd_distances']:<12}"
            f"{str(result['kd_correct']):<10}"
        )

        print(
            f"{dimension:<7}"
            f"{'Ball Tree':<12}"
            f"{result['ball_build']:<12.3f}"
            f"{result['ball_time']:<13.3f}"
            f"{result['ball_nodes']:<10}"
            f"{result['ball_distances']:<12}"
            f"{str(result['ball_correct']):<10}"
        )

        assert result["kd_correct"]

        assert result["ball_correct"]

        print("-" * 100)

    print("\nAll dimension experiments completed.")


# ----------------------------------------------------------
# 13. CATALOGUE SIZE EXPERIMENT
# ----------------------------------------------------------

def test_catalogue_sizes():

    print("\n3. CATALOGUE SIZE EXPERIMENT")

    print("-" * 85)

    print(
        f"{'Products':<15}"
        f"{'Method':<15}"
        f"{'Search ms':<15}"
        f"{'Distances':<15}"
        f"{'Exact?':<10}"
    )

    print("-" * 85)

    sizes = [100, 500, 1000, 2000]

    dimension = 4

    for size in sizes:

        result = compare_search_methods(
            dimension,
            size
        )

        print(
            f"{size:<15}"
            f"{'Exhaustive':<15}"
            f"{result['exact_time']:<15.3f}"
            f"{result['exact_distances']:<15}"
            f"{'Yes':<10}"
        )

        print(
            f"{size:<15}"
            f"{'KD Tree':<15}"
            f"{result['kd_time']:<15.3f}"
            f"{result['kd_distances']:<15}"
            f"{str(result['kd_correct']):<10}"
        )

        print(
            f"{size:<15}"
            f"{'Ball Tree':<15}"
            f"{result['ball_time']:<15.3f}"
            f"{result['ball_distances']:<15}"
            f"{str(result['ball_correct']):<10}"
        )

        assert result["kd_correct"]

        assert result["ball_correct"]

        print("-" * 85)

    print("\nAll catalogue size tests completed.")


# ----------------------------------------------------------
# 14. MAIN PROGRAM
# ----------------------------------------------------------

if __name__ == "__main__":

    print("=" * 75)

    print("SMART MARKETPLACE - SESSION 21")

    print("KD TREES AND BALL TREES")

    print("=" * 75)

    test_small_kd_tree()

    test_different_dimensions()

    test_catalogue_sizes()

    print("\n4. CORRECTNESS TESTS")

    print("-" * 65)

    print("KD Tree construction completed.")

    print("Ball Tree construction completed.")

    print("Exact exhaustive search completed.")

    print("KD Tree results verified against exact search.")

    print("Ball Tree results verified against exact search.")

    print("Distance calculation counts recorded.")

    print("Node examination counts recorded.")

    print("Low and high dimensional experiments completed.")

    print("\n" + "=" * 75)

    print("SESSION 21 MODULE COMPLETED")

    print("=" * 75)
