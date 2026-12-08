
# SMART MARKETPLACE
# SESSION 10 - CATEGORY PATH QUERIES

class CategoryTree:

    def __init__(self):

        self.tree = {
            "All Products": ["Electronics", "Fashion", "Home Appliances"],
            "Electronics": ["Mobiles", "Laptops", "Accessories"],
            "Fashion": ["Men Clothing", "Women Clothing"],
            "Home Appliances": ["Kitchen", "Furniture"]
        }

        self.parent = {}

        self.build_tree("All Products", None)

    def build_tree(self, category, parent):

        self.parent[category] = parent

        for child in self.tree.get(category, []):
            self.build_tree(child, category)

    def find_lca(self, category1, category2):

        if category1 not in self.parent or category2 not in self.parent:
            return None

        ancestors = set()
        current = category1

        while current is not None:
            ancestors.add(current)
            current = self.parent[current]

        current = category2

        while current is not None:
            if current in ancestors:
                return current
            current = self.parent[current]

        return None

    def find_path(self, category1, category2):

        lca = self.find_lca(category1, category2)

        if lca is None:
            return []

        path1 = []
        current = category1

        while current != lca:
            path1.append(current)
            current = self.parent[current]

        path1.append(lca)

        path2 = []
        current = category2

        while current != lca:
            path2.append(current)
            current = self.parent[current]

        return path1 + path2[::-1]

    def display_tree(self):

        print("\nCATEGORY TREE")

        for parent, children in self.tree.items():
            print(parent, "->", ", ".join(children))


def main():

    print("=" * 50)
    print("SMART MARKETPLACE - CATEGORY PATH QUERIES")
    print("=" * 50)

    category_tree = CategoryTree()

    category_tree.display_tree()

    print("\n1. LOWEST COMMON ANCESTOR")

    print("Mobiles and Laptops:",
          category_tree.find_lca("Mobiles", "Laptops"))

    print("Kitchen and Furniture:",
          category_tree.find_lca("Kitchen", "Furniture"))

    print("\n2. CATEGORY PATHS")

    print("Mobiles to Laptops:",
          " -> ".join(category_tree.find_path("Mobiles", "Laptops")))

    print("Mobiles to Women Clothing:",
          " -> ".join(category_tree.find_path("Mobiles", "Women Clothing")))

    print("\n3. INVALID CATEGORY")

    print("Mobiles to Books:",
          category_tree.find_path("Mobiles", "Books"))

    print("\n4. CORRECTNESS TESTS")

    assert category_tree.find_lca("Mobiles", "Laptops") == "Electronics"
    assert category_tree.find_lca("Kitchen", "Furniture") == "Home Appliances"
    assert category_tree.find_path("Mobiles", "Books") == []

    print("All category path tests passed successfully.")

    print("\n" + "=" * 50)
    print("CATEGORY PATH QUERY MODULE COMPLETED")
    print("=" * 50)


if __name__ == "__main__":
    main()
