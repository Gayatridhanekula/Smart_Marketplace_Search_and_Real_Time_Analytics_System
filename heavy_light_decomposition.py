
# ==========================================
# SMART MARKETPLACE
# SESSION 11 - HEAVY LIGHT DECOMPOSITION
# ==========================================

from collections import deque


class SegmentTree:

    def __init__(self, values):

        self.n = len(values)
        self.tree = [0] * (2 * self.n)

        for i in range(self.n):
            self.tree[self.n + i] = values[i]

        for i in range(self.n - 1, 0, -1):
            self.tree[i] = self.tree[2 * i] + self.tree[2 * i + 1]

    def range_sum(self, left, right):

        left += self.n
        right += self.n

        result = 0

        while left <= right:

            if left % 2 == 1:
                result += self.tree[left]
                left += 1

            if right % 2 == 0:
                result += self.tree[right]
                right -= 1

            left //= 2
            right //= 2

        return result


class HeavyLightDecomposition:

    def __init__(self, adjacency, values, root):

        self.adjacency = adjacency
        self.values = values
        self.parent = {}
        self.depth = {}
        self.subtree_size = {}
        self.heavy = {}
        self.head = {}
        self.position = {}
        self.current_position = 0

        self.calculate_sizes(root, None, 0)
        self.decompose(root, root)

        ordered_values = [0] * len(values)

        for node, position in self.position.items():
            ordered_values[position] = values[node]

        self.segment_tree = SegmentTree(ordered_values)

    def calculate_sizes(self, node, parent, depth):

        self.parent[node] = parent
        self.depth[node] = depth
        self.subtree_size[node] = 1
        self.heavy[node] = None

        largest_size = 0

        for child in self.adjacency[node]:

            if child == parent:
                continue

            self.subtree_size[node] += self.calculate_sizes(
                child, node, depth + 1
            )

            if self.subtree_size[child] > largest_size:
                largest_size = self.subtree_size[child]
                self.heavy[node] = child

        return self.subtree_size[node]

    def decompose(self, node, chain_head):

        self.head[node] = chain_head
        self.position[node] = self.current_position
        self.current_position += 1

        if self.heavy[node] is not None:
            self.decompose(self.heavy[node], chain_head)

        for child in self.adjacency[node]:

            if child == self.parent[node]:
                continue

            if child == self.heavy[node]:
                continue

            self.decompose(child, child)

    def path_sum(self, u, v):

        result = 0

        while self.head[u] != self.head[v]:

            if self.depth[self.head[u]] < self.depth[self.head[v]]:
                u, v = v, u

            result += self.segment_tree.range_sum(
                self.position[self.head[u]],
                self.position[u]
            )

            u = self.parent[self.head[u]]

        left = min(self.position[u], self.position[v])
        right = max(self.position[u], self.position[v])

        result += self.segment_tree.range_sum(left, right)

        return result


def naive_path_sum(adjacency, values, root, start, end):

    parent = {root: None}
    queue = deque([root])

    while queue:

        node = queue.popleft()

        for child in adjacency[node]:

            if child not in parent:
                parent[child] = node
                queue.append(child)

    ancestors = set()
    current = start

    while current is not None:
        ancestors.add(current)
        current = parent[current]

    current = end

    while current not in ancestors:
        current = parent[current]

    lca = current
    total = 0
    current = start

    while current != lca:
        total += values[current]
        current = parent[current]

    total += values[lca]
    current = end

    while current != lca:
        total += values[current]
        current = parent[current]

    return total


def is_connected(adjacency, start, target):

    visited = set()
    queue = deque([start])

    while queue:

        node = queue.popleft()

        if node == target:
            return True

        if node in visited:
            continue

        visited.add(node)

        for neighbour in adjacency[node]:

            if neighbour not in visited:
                queue.append(neighbour)

    return False


def move_category(adjacency, category, old_parent, new_parent):

    print("\nMoving category:", category)
    print("Old parent:", old_parent)
    print("New parent:", new_parent)

    adjacency[category].remove(old_parent)
    adjacency[old_parent].remove(category)

    print("CUT operation completed.")

    if is_connected(adjacency, category, new_parent):

        print("LINK rejected: It would create a cycle.")

        adjacency[category].append(old_parent)
        adjacency[old_parent].append(category)

        print("Old connection restored.")
        return False

    adjacency[category].append(new_parent)
    adjacency[new_parent].append(category)

    print("LINK operation completed successfully.")
    return True


def main():

    print("=" * 55)
    print("SMART MARKETPLACE - SESSION 11")
    print("HEAVY LIGHT DECOMPOSITION")
    print("=" * 55)

    adjacency = {

        "All Products": ["Electronics", "Fashion", "Home Appliances"],
        "Electronics": ["All Products", "Mobiles", "Laptops", "Accessories"],
        "Mobiles": ["Electronics"],
        "Laptops": ["Electronics"],
        "Accessories": ["Electronics"],
        "Fashion": ["All Products", "Men Clothing", "Women Clothing"],
        "Men Clothing": ["Fashion"],
        "Women Clothing": ["Fashion"],
        "Home Appliances": ["All Products", "Kitchen", "Furniture"],
        "Kitchen": ["Home Appliances"],
        "Furniture": ["Home Appliances"]
    }

    values = {

        "All Products": 0,
        "Electronics": 0,
        "Mobiles": 5,
        "Laptops": 8,
        "Accessories": 4,
        "Fashion": 0,
        "Men Clothing": 3,
        "Women Clothing": 6,
        "Home Appliances": 0,
        "Kitchen": 7,
        "Furniture": 2
    }

    print("\n1. CATEGORY PRODUCT COUNTS")

    for category, count in values.items():
        print(category, ":", count)

    hld = HeavyLightDecomposition(
        adjacency, values, "All Products"
    )

    print("\n2. HEAVY LIGHT DECOMPOSITION")

    for category in adjacency:
        print(
            category,
            "| Chain Head:", hld.head[category],
            "| Position:", hld.position[category]
        )

    print("\n3. PATH SUM QUERIES")

    result1 = hld.path_sum("Mobiles", "Laptops")
    result2 = hld.path_sum("Mobiles", "Women Clothing")

    print("Mobiles to Laptops:", result1)
    print("Mobiles to Women Clothing:", result2)

    print("\n4. COMPARE HLD WITH NAIVE METHOD")

    naive1 = naive_path_sum(
        adjacency, values, "All Products",
        "Mobiles", "Laptops"
    )

    naive2 = naive_path_sum(
        adjacency, values, "All Products",
        "Mobiles", "Women Clothing"
    )

    print("HLD result:", result1)
    print("Naive result:", naive1)
    print("HLD result:", result2)
    print("Naive result:", naive2)

    assert result1 == naive1
    assert result2 == naive2

    print("Both methods give the same results.")

    print("\n5. DYNAMIC CATEGORY MOVE TRACE")

    dynamic_tree = {
        node: list(neighbours)
        for node, neighbours in adjacency.items()
    }

    success = move_category(
        dynamic_tree,
        "Women Clothing",
        "Fashion",
        "Electronics"
    )

    assert success is True

    success = move_category(
        dynamic_tree,
        "Electronics",
        "All Products",
        "Mobiles"
    )

    assert success is False

    print("\n6. CORRECTNESS TESTS")

    # Correct expected path sums:
    # Mobiles -> Electronics -> Laptops = 5 + 0 + 8 = 13
    # Mobiles -> Electronics -> All Products -> Fashion
    # -> Women Clothing = 5 + 0 + 0 + 0 + 6 = 11

    assert result1 == 13
    assert result2 == 11

    print("All HLD and path sum tests passed.")
    print("Dynamic link/cut checks passed.")

    print("\n" + "=" * 55)
    print("SESSION 11 MODULE COMPLETED")
    print("=" * 55)


if __name__ == "__main__":
    main()
