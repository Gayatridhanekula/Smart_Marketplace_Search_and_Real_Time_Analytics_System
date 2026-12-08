
from collections import OrderedDict
import time

# ============================================================
# SESSION 33: SEARCH CACHING AND QUERY OPTIMIZATION
# ============================================================

products = [
    {"id": 1, "name": "Laptop", "category": "Electronics", "price": 50000},
    {"id": 2, "name": "Mobile Phone", "category": "Electronics", "price": 20000},
    {"id": 3, "name": "Headphones", "category": "Electronics", "price": 1500},
    {"id": 4, "name": "Keyboard", "category": "Electronics", "price": 1200},
    {"id": 5, "name": "Smart Watch", "category": "Electronics", "price": 3000},
    {"id": 6, "name": "Shoes", "category": "Fashion", "price": 2500},
    {"id": 7, "name": "T-Shirt", "category": "Fashion", "price": 800},
    {"id": 8, "name": "Backpack", "category": "Fashion", "price": 1800},
    {"id": 9, "name": "Table", "category": "Furniture", "price": 7000},
    {"id": 10, "name": "Chair", "category": "Furniture", "price": 3500}
]


# 1. QUERY NORMALIZATION

def normalize_query(query):
    return " ".join(query.lower().strip().split())


# 2. BASIC PRODUCT SEARCH

def search_products(query, catalogue):
    query = normalize_query(query)
    results = []

    for product in catalogue:
        searchable_text = (
            product["name"] + " " + product["category"]
        ).lower()

        if query in searchable_text:
            results.append(product)

    return results


# 3. LRU CACHE

class SearchCache:

    def __init__(self, capacity=3):
        if capacity <= 0:
            raise ValueError("Capacity must be positive")

        self.capacity = capacity
        self.cache = OrderedDict()
        self.hits = 0
        self.misses = 0
        self.evictions = 0

    def get(self, key):
        if key not in self.cache:
            self.misses += 1
            return None

        self.hits += 1
        self.cache.move_to_end(key)
        return self.cache[key]

    def put(self, key, value):
        if key in self.cache:
            self.cache[key] = value
            self.cache.move_to_end(key)
            return

        if len(self.cache) >= self.capacity:
            removed_key, _ = self.cache.popitem(last=False)
            self.evictions += 1
            print("Cache eviction:", removed_key)

        self.cache[key] = value

    def statistics(self):
        total = self.hits + self.misses
        hit_rate = (self.hits / total * 100) if total else 0

        print("\nCACHE STATISTICS")
        print("Hits:", self.hits)
        print("Misses:", self.misses)
        print("Evictions:", self.evictions)
        print("Hit rate:", round(hit_rate, 2), "%")
        print("Cache size:", len(self.cache))
        print("Capacity:", self.capacity)


# 4. CACHED SEARCH SERVICE

class CachedSearchService:

    def __init__(self, catalogue, capacity=3):
        self.catalogue = catalogue
        self.cache = SearchCache(capacity)

    def search(self, query):
        normalized = normalize_query(query)

        cached_result = self.cache.get(normalized)

        if cached_result is not None:
            return cached_result

        result = search_products(normalized, self.catalogue)
        self.cache.put(normalized, result)

        return result


# 5. DISPLAY RESULTS

def display_results(results):
    if not results:
        print("No products found.")
        return

    for product in results:
        print(
            product["name"],
            "| Category:", product["category"],
            "| Price: ₹", product["price"]
        )


# 6. REPEATED QUERY EXPERIMENT

def repeated_query_experiment():
    print("\n1. REPEATED QUERY EXPERIMENT")
    print("=" * 60)

    service = CachedSearchService(products, 3)

    queries = [
        "Laptop", "Mobile", "Laptop",
        "Headphones", "Laptop", "Mobile"
    ]

    for query in queries:
        print("\nSearching:", query)
        display_results(service.search(query))

    service.cache.statistics()


# 7. NORMALIZATION EXPERIMENT

def normalization_experiment():
    print("\n2. QUERY NORMALIZATION EXPERIMENT")
    print("=" * 60)

    service = CachedSearchService(products, 5)

    queries = ["Laptop", " laptop ", "LAPTOP", "  Laptop  "]

    for query in queries:
        result = service.search(query)

        print(
            "Original:", repr(query),
            "| Normalized:", normalize_query(query),
            "| Results:", len(result)
        )

    service.cache.statistics()


# 8. LRU EVICTION EXPERIMENT

def lru_eviction_experiment():
    print("\n3. LRU EVICTION EXPERIMENT")
    print("=" * 60)

    cache = SearchCache(3)

    cache.put("A", [1])
    cache.put("B", [2])
    cache.put("C", [3])

    cache.get("A")
    cache.put("D", [4])

    assert "A" in cache.cache
    assert "B" not in cache.cache
    assert "C" in cache.cache
    assert "D" in cache.cache
    assert len(cache.cache) == 3

    print("LRU eviction test passed.")


# 9. PERFORMANCE EXPERIMENT

def performance_experiment():
    print("\n4. CACHED VERSUS UNCACHED SEARCH")
    print("=" * 60)

    queries = [
        "Laptop", "Mobile", "Headphones",
        "Laptop", "Mobile", "Laptop", "Shoes", "Laptop"
    ]

    service = CachedSearchService(products, 5)

    start = time.perf_counter()
    cached_results = [service.search(q) for q in queries]
    cached_time = time.perf_counter() - start

    start = time.perf_counter()
    direct_results = [
        search_products(q, products) for q in queries
    ]
    direct_time = time.perf_counter() - start

    assert cached_results == direct_results

    print("Cached time:", round(cached_time, 8), "seconds")
    print("Uncached time:", round(direct_time, 8), "seconds")
    print("Cached and uncached results are identical.")

    service.cache.statistics()


# 10. CORRECTNESS TESTS

def correctness_tests():
    print("\n5. CORRECTNESS TESTS")
    print("=" * 60)

    # Test 1: Normalization
    assert normalize_query(" LAPTOP ") == "laptop"
    assert normalize_query("Mobile   Phone") == "mobile phone"
    print("Query normalization test passed.")

    # Test 2: Basic search
    result = search_products("laptop", products)
    assert len(result) == 1
    assert result[0]["name"] == "Laptop"
    print("Basic product search test passed.")

    # Test 3: Repeated query
    service = CachedSearchService(products, 3)
    first = service.search("Laptop")
    second = service.search("Laptop")

    assert first == second
    assert service.cache.hits == 1
    assert service.cache.misses == 1
    print("Repeated query caching test passed.")

    # Test 4: LRU eviction
    cache = SearchCache(3)
    cache.put("A", [1])
    cache.put("B", [2])
    cache.put("C", [3])
    cache.get("A")
    cache.put("D", [4])

    assert "A" in cache.cache
    assert "B" not in cache.cache
    assert "C" in cache.cache
    assert "D" in cache.cache
    print("LRU eviction test passed.")

    # Test 5: Capacity
    assert len(cache.cache) == 3
    assert cache.evictions == 1
    print("Cache capacity test passed.")

    # Test 6: Hit rate using a separate cache
    hit_cache = SearchCache(3)
    hit_cache.put("Laptop", ["Laptop result"])

    hit_cache.get("Laptop")   # One hit
    hit_cache.get("Mobile")   # One miss

    total = hit_cache.hits + hit_cache.misses
    hit_rate = hit_cache.hits / total * 100

    assert hit_cache.hits == 1
    assert hit_cache.misses == 1
    assert hit_rate == 50.0

    print("Cache hit-rate calculation test passed.")

    # Test 7: Cached and direct result comparison
    cached_service = CachedSearchService(products, 5)

    for query in ["Laptop", "Shoes", "Mobile"]:
        cached_result = cached_service.search(query)
        direct_result = search_products(query, products)

        assert cached_result == direct_result

    print("Cached versus uncached result test passed.")


# ============================================================
# MAIN PROGRAM
# ============================================================

def main():
    print("=" * 75)
    print("SMART MARKETPLACE")
    print("SESSION 33 - SEARCH CACHING AND QUERY OPTIMIZATION")
    print("=" * 75)

    repeated_query_experiment()
    normalization_experiment()
    lru_eviction_experiment()
    performance_experiment()
    correctness_tests()

    print("\n" + "=" * 75)
    print("SESSION 33 MODULE COMPLETED")
    print("=" * 75)


if __name__ == "__main__":
    main()
