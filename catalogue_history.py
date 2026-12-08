
# ==========================================
# SMART MARKETPLACE
# MODULE 2 - SESSION 9
# SUFFIX ARRAY PRODUCT SEARCH
# ==========================================


# 1. SUFFIX ARRAY CLASS

class SuffixArray:

    def __init__(self, text):

        self.text = text.lower()

        self.suffix_array = sorted(
            range(len(self.text)),
            key=lambda index: self.text[index:]
        )

    def search(self, keyword):

        keyword = keyword.lower()

        left = 0
        right = len(self.suffix_array)

        while left < right:

            middle = (left + right) // 2

            start = self.suffix_array[middle]

            current_suffix = self.text[start:]

            if current_suffix < keyword:
                left = middle + 1
            else:
                right = middle

        if left < len(self.suffix_array):

            start = self.suffix_array[left]

            current_suffix = self.text[start:]

            return current_suffix.startswith(keyword)

        return False


# 2. MARKETPLACE PRODUCT DATA

products = [

    {
        "id": 1,
        "name": "Wireless Headphones",
        "category": "Electronics",
        "price": 1500
    },

    {
        "id": 2,
        "name": "HP Laptop",
        "category": "Computers",
        "price": 55000
    },

    {
        "id": 3,
        "name": "Samsung Smartphone",
        "category": "Mobiles",
        "price": 25000
    },

    {
        "id": 4,
        "name": "Bluetooth Speaker",
        "category": "Electronics",
        "price": 2000
    },

    {
        "id": 5,
        "name": "Apple iPhone",
        "category": "Mobiles",
        "price": 65000
    },

    {
        "id": 6,
        "name": "Wireless Mouse",
        "category": "Accessories",
        "price": 800
    }

]


# 3. BUILD PRODUCT SEARCH INDEX

def build_search_index(products):

    search_index = {}

    for product in products:

        product_name = product["name"]

        search_index[product["id"]] = SuffixArray(
            product_name
        )

    return search_index


# 4. SEARCH MARKETPLACE PRODUCTS

def search_products(keyword, products, search_index):

    results = []

    for product in products:

        product_id = product["id"]

        suffix_array = search_index[product_id]

        if suffix_array.search(keyword):

            results.append(product)

    return results


# 5. DISPLAY SEARCH RESULTS

def display_results(results):

    if len(results) == 0:

        print("No matching products found.")
        return

    print("\nMatching Products:")

    for product in results:

        print("--------------------------------")

        print("Product ID:", product["id"])
        print("Product Name:", product["name"])
        print("Category:", product["category"])
        print("Price: Rs.", product["price"])

    print("--------------------------------")

    print("Total matching products:", len(results))


# 6. MAIN PROGRAM

def main():

    print("=" * 55)
    print("SMART MARKETPLACE - SUFFIX ARRAY SEARCH")
    print("=" * 55)

    print("\nTotal products:", len(products))

    print("\nBuilding suffix array search index...")

    search_index = build_search_index(products)

    print("Search index created successfully.")

    # Search example 1

    print("\n1. SEARCH FOR 'phone'")

    results = search_products(
        "phone", products, search_index
    )

    display_results(results)

    # Search example 2

    print("\n2. SEARCH FOR 'wireless'")

    results = search_products(
        "wireless", products, search_index
    )

    display_results(results)

    # Search example 3

    print("\n3. SEARCH FOR 'laptop'")

    results = search_products(
        "laptop", products, search_index
    )

    display_results(results)

    # Search example 4

    print("\n4. SEARCH FOR 'camera'")

    results = search_products(
        "camera", products, search_index
    )

    display_results(results)

    # 7. CORRECTNESS TEST

    print("\n5. SEARCH CORRECTNESS TEST")

    assert len(search_products(
        "phone", products, search_index
    )) == 3

    assert len(search_products(
        "wireless", products, search_index
    )) == 2

    assert len(search_products(
        "laptop", products, search_index
    )) == 1

    assert len(search_products(
        "camera", products, search_index
    )) == 0

    print("All search tests passed successfully.")

    print("\n" + "=" * 55)
    print("SUFFIX ARRAY SEARCH MODULE COMPLETED")
    print("=" * 55)


if __name__ == "__main__":
    main()
