
import json
import math
import re
from copy import deepcopy
from collections import Counter, deque
from datetime import datetime
from pathlib import Path


# ============================================================
# SESSION 36: SMART MARKETPLACE INTEGRATED DEMONSTRATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
REPORT_FILE = BASE_DIR / "session36_final_report.json"

PRODUCTS = [
    {
        "id": 1,
        "name": "Samsung Galaxy S24",
        "category": "Electronics",
        "description": "Android smartphone with excellent camera",
        "price": 75000,
        "stock": 12
    },
    {
        "id": 2,
        "name": "Apple iPhone 15",
        "category": "Electronics",
        "description": "Premium smartphone with advanced camera",
        "price": 80000,
        "stock": 8
    },
    {
        "id": 3,
        "name": "Dell Inspiron Laptop",
        "category": "Computers",
        "description": "Laptop for programming and office work",
        "price": 65000,
        "stock": 5
    },
    {
        "id": 4,
        "name": "HP Pavilion Laptop",
        "category": "Computers",
        "description": "Laptop for students and professionals",
        "price": 58000,
        "stock": 0
    },
    {
        "id": 5,
        "name": "Sony Wireless Headphones",
        "category": "Accessories",
        "description": "Wireless headphones with noise cancellation",
        "price": 12000,
        "stock": 20
    },
    {
        "id": 6,
        "name": "Boat Bluetooth Speaker",
        "category": "Accessories",
        "description": "Portable wireless bluetooth speaker",
        "price": 3000,
        "stock": 15
    },
    {
        "id": 7,
        "name": "Canon DSLR Camera",
        "category": "Electronics",
        "description": "Digital camera for photography",
        "price": 55000,
        "stock": 4
    },
    {
        "id": 8,
        "name": "Logitech Wireless Mouse",
        "category": "Accessories",
        "description": "Wireless computer mouse",
        "price": 1500,
        "stock": 30
    }
]


def normalize_products(products):
    """Accept either a list or a dictionary of products."""
    if isinstance(products, dict):
        products = list(products.values())

    if not isinstance(products, (list, tuple)):
        raise TypeError("Products must be a list or dictionary")

    return [deepcopy(product) for product in products]


# ============================================================
# 1. CATALOGUE VERSION MANAGEMENT
# ============================================================

class Catalogue:
    def __init__(self, products):
        self.products = normalize_products(products)
        self.history = {1: deepcopy(self.products)}
        self.version = 1

    def update(self, product_id, **changes):
        for product in self.products:
            if product["id"] == product_id:
                product.update(changes)
                self.version += 1
                self.history[self.version] = deepcopy(self.products)
                return True

        return False

    def get_version(self, version):
        if version not in self.history:
            raise ValueError("Catalogue version not found")

        return deepcopy(self.history[version])


# ============================================================
# 2. TEXT PROCESSING AND FILTERING
# ============================================================

def tokenize(text):
    return re.findall(r"[a-z0-9]+", str(text).lower())


def product_text(product):
    return (
        f'{product["name"]} '
        f'{product["category"]} '
        f'{product["description"]}'
    )


def apply_filters(products, category=None,
                  in_stock_only=False, max_price=None):

    filtered = []

    for product in normalize_products(products):

        if category is not None:
            if product["category"].lower() != category.lower():
                continue

        if in_stock_only and product["stock"] <= 0:
            continue

        if max_price is not None and product["price"] > max_price:
            continue

        filtered.append(product)

    return filtered


# ============================================================
# 3. BASELINE SEARCH
# ============================================================

def baseline_search(products, query):
    terms = set(tokenize(query))
    results = []

    for product in normalize_products(products):
        text = set(tokenize(product_text(product)))
        score = len(terms.intersection(text))

        if score > 0:
            results.append((product, score))

    return sorted(results, key=lambda item: item[1], reverse=True)


# ============================================================
# 4. LEXICAL SEARCH (BM25-STYLE)
# ============================================================

def lexical_search(products, query):
    products = normalize_products(products)
    query_terms = tokenize(query)

    documents = [tokenize(product_text(p)) for p in products]
    total_docs = len(documents)

    if total_docs == 0:
        return []

    average_length = sum(map(len, documents)) / total_docs
    average_length = max(average_length, 1)

    k1 = 1.5
    b = 0.75
    scores = []

    for product, document in zip(products, documents):
        frequencies = Counter(document)
        score = 0

        for term in query_terms:
            document_frequency = sum(
                1 for doc in documents if term in doc
            )

            idf = math.log(
                1 + (total_docs - document_frequency + 0.5)
                / (document_frequency + 0.5)
            )

            frequency = frequencies[term]
            length = len(document)

            denominator = frequency + k1 * (
                1 - b + b * length / average_length
            )

            if denominator:
                score += idf * (
                    frequency * (k1 + 1) / denominator
                )

        if score > 0:
            scores.append((product, score))

    return sorted(scores, key=lambda item: item[1], reverse=True)


# ============================================================
# 5. VECTOR SEARCH USING TOKEN FREQUENCIES
# ============================================================

def cosine_similarity(vector_a, vector_b):
    terms = set(vector_a) | set(vector_b)

    dot = sum(vector_a.get(t, 0) * vector_b.get(t, 0)
              for t in terms)

    norm_a = math.sqrt(sum(v * v for v in vector_a.values()))
    norm_b = math.sqrt(sum(v * v for v in vector_b.values()))

    if norm_a == 0 or norm_b == 0:
        return 0

    return dot / (norm_a * norm_b)


def vector_search(products, query):
    results = []
    query_vector = Counter(tokenize(query))

    for product in normalize_products(products):
        product_vector = Counter(tokenize(product_text(product)))
        score = cosine_similarity(query_vector, product_vector)

        if score > 0:
            results.append((product, score))

    return sorted(results, key=lambda item: item[1], reverse=True)


# ============================================================
# 6. HYBRID SEARCH USING RECIPROCAL RANK FUSION
# ============================================================

def hybrid_search(products, query):
    lexical = lexical_search(products, query)
    vector = vector_search(products, query)

    fused_scores = {}
    product_lookup = {}
    rank_constant = 60

    for result_list in (lexical, vector):
        for rank, (product, score) in enumerate(result_list, start=1):
            product_id = product["id"]
            product_lookup[product_id] = product
            fused_scores[product_id] = (
                fused_scores.get(product_id, 0)
                + 1 / (rank_constant + rank)
            )

    ranked = sorted(
        fused_scores.items(),
        key=lambda item: item[1],
        reverse=True
    )

    return [
        (product_lookup[product_id], score)
        for product_id, score in ranked
    ]


# ============================================================
# 7. RERANKING
# ============================================================

def rerank_results(results):
    reranked = []

    for product, original_score in results:
        stock_bonus = 0.05 if product["stock"] > 0 else 0
        final_score = original_score + stock_bonus

        reranked.append((product, final_score))

    return sorted(
        reranked,
        key=lambda item: item[1],
        reverse=True
    )


# ============================================================
# 8. SEARCH EVALUATION
# ============================================================

def mean_reciprocal_rank(results, relevant_ids):
    for rank, (product, _) in enumerate(results, start=1):
        if product["id"] in relevant_ids:
            return 1 / rank

    return 0


def ndcg_at_k(results, relevant_ids, k=5):
    dcg = 0

    for rank, (product, _) in enumerate(results[:k], start=1):
        if product["id"] in relevant_ids:
            dcg += 1 / math.log2(rank + 1)

    ideal_relevant = min(len(relevant_ids), k)
    ideal_dcg = sum(
        1 / math.log2(rank + 1)
        for rank in range(1, ideal_relevant + 1)
    )

    return dcg / ideal_dcg if ideal_dcg else 0


# ============================================================
# 9. REAL-TIME EVENT REPLAY
# ============================================================

class EventReplay:
    def __init__(self, max_events=5):
        self.events = deque(maxlen=max_events)

    def add_event(self, event):
        self.events.append({
            "event": event,
            "timestamp": datetime.now().isoformat()
        })

    def replay(self):
        return list(self.events)


# ============================================================
# 10. CORRECTNESS TESTS
# ============================================================

def correctness_tests(catalogue):
    print("\n10. CORRECTNESS TESTS")

    products = catalogue.products

    # Test 1: List input
    assert len(normalize_products(products)) == len(products)
    print("PASS: Product list normalization")

    # Test 2: Dictionary input
    product_dict = {p["id"]: p for p in products}
    assert len(normalize_products(product_dict)) == len(products)
    print("PASS: Product dictionary normalization")

    # Test 3: Price filter
    affordable = apply_filters(products, max_price=10000)
    assert all(p["price"] <= 10000 for p in affordable)
    print("PASS: Maximum price filtering")

    # Test 4: Category filter
    electronics = apply_filters(products, category="Electronics")
    assert all(p["category"] == "Electronics" for p in electronics)
    print("PASS: Category filtering")

    # Test 5: Stock filter
    available = apply_filters(products, in_stock_only=True)
    assert all(p["stock"] > 0 for p in available)
    print("PASS: Stock filtering")

    # Test 6: Search
    results = hybrid_search(products, "wireless")
    assert len(results) > 0
    print("PASS: Hybrid search")

    # Test 7: Version history
    old_version = catalogue.get_version(1)
    assert len(old_version) == len(products)
    print("PASS: Catalogue version history")

    # Test 8: Event capacity
    replay = EventReplay(max_events=3)
    for number in range(5):
        replay.add_event(f"event-{number}")

    assert len(replay.replay()) == 3
    print("PASS: Bounded event replay")


# ============================================================
# 11. MAIN INTEGRATED DEMONSTRATION
# ============================================================

def main():
    print("=" * 75)
    print("SMART MARKETPLACE SEARCH AND REAL-TIME ANALYTICS SYSTEM")
    print("SESSION 36: FINAL INTEGRATED DEMONSTRATION")
    print("=" * 75)

    catalogue = Catalogue(PRODUCTS)

    # Catalogue import
    print("\n1. CATALOGUE IMPORT")
    print("Products imported:", len(catalogue.products))
    print("Catalogue version:", catalogue.version)

    # Catalogue update
    print("\n2. CATALOGUE VERSION MANAGEMENT")
    catalogue.update(1, stock=15)
    print("Updated Samsung Galaxy S24 stock to 15")
    print("Current version:", catalogue.version)
    print("Previous version product count:",
          len(catalogue.get_version(1)))

    # Stock update
    print("\n3. STOCK UPDATE")
    in_stock = apply_filters(catalogue.products, in_stock_only=True)
    print("Products currently in stock:", len(in_stock))

    query = "wireless electronics"

    # Baseline search
    print("\n4. BASELINE SEARCH")
    baseline = baseline_search(catalogue.products, query)
    print("Results:", len(baseline))

    # Lexical search
    print("\n5. LEXICAL SEARCH")
    lexical = lexical_search(catalogue.products, query)
    print("Results:", len(lexical))

    # Vector search
    print("\n6. VECTOR SEARCH")
    vector = vector_search(catalogue.products, query)
    print("Results:", len(vector))

    # Hybrid search
    print("\n7. HYBRID SEARCH")
    hybrid = hybrid_search(catalogue.products, query)
    print("Results:", len(hybrid))

    # Reranking
    print("\n8. RERANKING")
    reranked = rerank_results(hybrid)

    for rank, (product, score) in enumerate(reranked[:5], start=1):
        print(
            f"{rank}. {product['name']} | "
            f"Price: Rs. {product['price']} | "
            f"Stock: {product['stock']} | "
            f"Score: {score:.4f}"
        )

    # Evaluation
    print("\n9. SEARCH EVALUATION")

    relevant_ids = {1, 2, 7}

    mrr = mean_reciprocal_rank(reranked, relevant_ids)
    ndcg = ndcg_at_k(reranked, relevant_ids, k=5)

    print(f"Mean Reciprocal Rank (MRR): {mrr:.4f}")
    print(f"NDCG@5: {ndcg:.4f}")

    # Event replay
    print("\n10. REAL-TIME EVENT REPLAY")

    event_system = EventReplay(max_events=5)

    events = [
        "product_view",
        "search_query",
        "add_to_cart",
        "stock_update",
        "purchase",
        "product_review"
    ]

    for event in events:
        event_system.add_event(event)
        print("Event received:", event)

    print("Events retained:", len(event_system.replay()))

    # Correctness tests
    correctness_tests(catalogue)

    # Final report
    report = {
        "project": "Smart Marketplace Search and Real-Time Analytics System",
        "session": 36,
        "execution_time": datetime.now().isoformat(),
        "catalogue_products": len(catalogue.products),
        "catalogue_version": catalogue.version,
        "baseline_results": len(baseline),
        "lexical_results": len(lexical),
        "vector_results": len(vector),
        "hybrid_results": len(hybrid),
        "reranked_results": len(reranked),
        "mrr": round(mrr, 4),
        "ndcg_at_5": round(ndcg, 4),
        "events_retained": len(event_system.replay()),
        "correctness_tests": "PASSED"
    }

    with open(REPORT_FILE, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\n11. FINAL REPORT")
    print("Report saved to:", REPORT_FILE.name)

    print("\n" + "=" * 75)
    print("SESSION 36 MODULE COMPLETED")
    print("ALL INTEGRATED DEMONSTRATIONS AND TESTS PASSED")
    print("=" * 75)


if __name__ == "__main__":
    main()


