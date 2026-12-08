
# ==========================================
# SMART MARKETPLACE
# MODULE 2 - SESSION 8
# PERSISTENT CATALOGUE SNAPSHOTS
# ==========================================


# 1. PERSISTENT SEGMENT TREE

class PersistentSegmentTree:

    def __init__(self, data):

        self.n = len(data)
        self.nodes = []

        self.root = self.build(data, 0, self.n)

        # Store every version's root
        self.versions = [self.root]

    def build(self, data, left, right):

        if right - left == 1:

            self.nodes.append({
                "sum": data[left],
                "left": -1,
                "right": -1
            })

            return len(self.nodes) - 1

        mid = (left + right) // 2

        left_child = self.build(data, left, mid)
        right_child = self.build(data, mid, right)

        total = (
            self.nodes[left_child]["sum"]
            + self.nodes[right_child]["sum"]
        )

        self.nodes.append({
            "sum": total,
            "left": left_child,
            "right": right_child
        })

        return len(self.nodes) - 1

    def update(self, node, left, right, index, value):

        # Create a new node instead of changing old node
        new_node = self.nodes[node].copy()

        self.nodes.append(new_node)

        new_index = len(self.nodes) - 1

        if right - left == 1:

            self.nodes[new_index]["sum"] = value

            return new_index

        mid = (left + right) // 2

        if index < mid:

            updated_child = self.update(
                self.nodes[node]["left"],
                left,
                mid,
                index,
                value
            )

            self.nodes[new_index]["left"] = updated_child

        else:

            updated_child = self.update(
                self.nodes[node]["right"],
                mid,
                right,
                index,
                value
            )

            self.nodes[new_index]["right"] = updated_child

        left_child = self.nodes[new_index]["left"]
        right_child = self.nodes[new_index]["right"]

        self.nodes[new_index]["sum"] = (
            self.nodes[left_child]["sum"]
            + self.nodes[right_child]["sum"]
        )

        return new_index

    def create_version(self, version, index, value):

        if index < 0 or index >= self.n:
            raise ValueError("Invalid product index")

        if version < 0 or version >= len(self.versions):
            raise ValueError("Invalid version number")

        old_root = self.versions[version]

        new_root = self.update(
            old_root,
            0,
            self.n,
            index,
            value
        )

        self.versions.append(new_root)

        return len(self.versions) - 1

    def range_sum(self, node, left, right, query_left, query_right):

        if query_right <= left or right <= query_left:
            return 0

        if query_left <= left and right <= query_right:
            return self.nodes[node]["sum"]

        mid = (left + right) // 2

        left_result = self.range_sum(
            self.nodes[node]["left"],
            left,
            mid,
            query_left,
            query_right
        )

        right_result = self.range_sum(
            self.nodes[node]["right"],
            mid,
            right,
            query_left,
            query_right
        )

        return left_result + right_result

    def get_range_sum(self, version, left, right):

        if version < 0 or version >= len(self.versions):
            raise ValueError("Invalid version number")

        if left < 0 or right > self.n or left > right:
            raise ValueError("Invalid range")

        if left == right:
            return 0

        root = self.versions[version]

        return self.range_sum(
            root,
            0,
            self.n,
            left,
            right
        )


# 2. MARKETPLACE EXAMPLE

def main():

    print("=" * 55)
    print("SMART MARKETPLACE - PERSISTENT CATALOGUE")
    print("=" * 55)

    products = [
        10, 20, 30, 40, 50
    ]

    print("\nInitial product inventory:")
    print(products)

    # Create persistent tree

    catalogue = PersistentSegmentTree(products)

    print("\n1. VERSION 0 - ORIGINAL INVENTORY")

    print("Total stock:",
          catalogue.get_range_sum(0, 0, 5))

    # Create Version 1

    print("\n2. VERSION 1 - UPDATE PRODUCT STOCK")

    version1 = catalogue.create_version(
        0, 1, 25
    )

    print("Updated Product 2 stock from 20 to 25.")

    print("Version 1 total stock:",
          catalogue.get_range_sum(version1, 0, 5))

    # Create Version 2

    print("\n3. VERSION 2 - ANOTHER STOCK UPDATE")

    version2 = catalogue.create_version(
        version1, 3, 60
    )

    print("Updated Product 4 stock from 40 to 60.")

    print("Version 2 total stock:",
          catalogue.get_range_sum(version2, 0, 5))

    # Display old versions

    print("\n4. VIEW ALL CATALOGUE VERSIONS")

    for version in range(len(catalogue.versions)):

        total = catalogue.get_range_sum(
            version, 0, 5
        )

        print("Version", version, "- Total Stock:", total)

    # Compare versions

    print("\n5. COMPARE INVENTORY VERSIONS")

    print("Version 0 total:",
          catalogue.get_range_sum(0, 0, 5))

    print("Version 1 total:",
          catalogue.get_range_sum(1, 0, 5))

    print("Version 2 total:",
          catalogue.get_range_sum(2, 0, 5))

    # Range query

    print("\n6. RANGE QUERY")

    print("Version 2 stock of products 2 to 4:",
          catalogue.get_range_sum(2, 1, 4))

    # Verify old versions

    print("\n7. PERSISTENCE CHECK")

    assert catalogue.get_range_sum(0, 0, 5) == 150
    assert catalogue.get_range_sum(1, 0, 5) == 155
    assert catalogue.get_range_sum(2, 0, 5) == 175

    print("Old versions remain unchanged.")
    print("Persistence test passed successfully.")

    print("\n" + "=" * 55)
    print("PERSISTENT CATALOGUE MODULE COMPLETED")
    print("=" * 55)


if __name__ == "__main__":
    main()
