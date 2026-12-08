
import math
import re
from collections import Counter


# ============================================================
# SMART MARKETPLACE
# SESSION 32 - HYBRID SEARCH AND SCORE FUSION
# ============================================================

print("=" * 75)
print("SMART MARKETPLACE - SESSION 32")
print("HYBRID SEARCH AND SCORE FUSION")
print("=" * 75)


# ------------------------------------------------------------
# 1. PRODUCT CATALOGUE
# ------------------------------------------------------------

products = [
    {
        "id": 1,
        "name": "Samsung Galaxy Smartphone",
        "description": "Android mobile phone with excellent camera",
        "category": "Mobiles",
        "vector": [0.9, 0.8, 0.1, 0.2]
    },
    {
        "id": 2,
        "name": "Apple iPhone Smartphone",
        "description": "Premium smartphone with advanced camera",
        "category": "Mobiles",
        "vector": [0.85, 0.9, 0.1, 0.25]
    },
    {
        "id": 3,
        "name": "Dell Laptop Computer",
        "description": "Powerful laptop for programming and office work",
        "category": "Computers",
        "vector": [0.1, 0.2, 0.95, 0.8]
    },
    {
        "id": 4,
        "name": "HP Gaming Laptop",
        "description": "High performance laptop with gaming graphics",
        "category": "Computers",
        "vector": [0.15, 0.25, 0.9, 0.95]
    },
    {
        "id": 5,
        "name": "Wireless Bluetooth Headphones",
        "description": "Noise cancellation headphones with clear sound",
        "category": "Audio",
        "vector": [0.8, 0.1, 0.1, 0.3]
    },
    {
        "id": 6,
        "name": "Bluetooth Wireless Mouse",
        "description": "Computer mouse with wireless connectivity",
        "category": "Accessories",
        "vector": [0.2, 0.1, 0.7, 0.4]
    },
    {
        "id": 7,
        "name": "Mechanical Gaming Keyboard",
        "description": "RGB keyboard for gaming and typing",
        "category": "Accessories",
        "vector": [0.1, 0.2, 0.85, 0.75]
    },
    {
        "id": 8,
        "name": "Smart Watch",
        "description": "Fitness tracking watch with heart rate monitoring",
        "category": "Wearables",
        "vector": [0.7, 0.8, 0.1, 0.1]
    }
]


# ------------------------------------------------------------
# 2. TEXT TOKENIZATION
# ------------------------------------------------------------

def tokenize(text):

    return re.findall(
        r"[a-z0-9]+",
        text.lower()
    )


documents = []

for product in products:

    text = (
        product["name"] + " " +
        product["description"] + " " +
        product["category"]
    )

    documents.append(tokenize(text))


# ------------------------------------------------------------
# 3. BM25 LEXICAL SEARCH
# ------------------------------------------------------------

class BM25:

    def __init__(self, documents, k1=1.5, b=0.75):

        self.documents = documents
        self.k1 = k1
        self.b = b

        self.N = len(documents)

        self.lengths = [
            len(document)
            for document in documents
        ]

        self.average_length = (
            sum(self.lengths) / self.N
        )

        self.term_frequencies = [
            Counter(document)
            for document in documents
        ]

        self.document_frequency = Counter()

        for document in documents:

            for term in set(document):

                self.document_frequency[term] += 1

    def idf(self, term):

        df = self.document_frequency.get(term, 0)

        return math.log(
            1 + (
                self.N - df + 0.5
            ) / (
                df + 0.5
            )
        )

    def search(self, query):

        query_terms = tokenize(query)

        results = []

        for document_id in range(self.N):

            score = 0

            for term in query_terms:

                tf = self.term_frequencies[
                    document_id
                ].get(term, 0)

                if tf == 0:
                    continue

                numerator = tf * (self.k1 + 1)

                denominator = tf + self.k1 * (
                    1 - self.b +
                    self.b * (
                        self.lengths[document_id] /
                        self.average_length
                    )
                )

                score += self.idf(term) * (
                    numerator / denominator
                )

            if score > 0:

                results.append(
                    (document_id, score)
                )

        return sorted(
            results,
            key=lambda item: item[1],
            reverse=True
        )


bm25 = BM25(documents)


# ------------------------------------------------------------
# 4. SEMANTIC VECTOR SEARCH
# ------------------------------------------------------------

def cosine_similarity(vector_a, vector_b):

    dot = sum(
        a * b
        for a, b in zip(vector_a, vector_b)
    )

    norm_a = math.sqrt(
        sum(a * a for a in vector_a)
    )

    norm_b = math.sqrt(
        sum(b * b for b in vector_b)
    )

    if norm_a == 0 or norm_b == 0:
        return 0

    return dot / (norm_a * norm_b)


# Educational query vectors.
# These are manually assigned demonstration vectors,
# not embeddings generated by a trained language model.

query_vectors = {
    "mobile camera": [0.9, 0.85, 0.1, 0.2],
    "gaming computer": [0.1, 0.2, 0.95, 0.9],
    "wireless audio": [0.85, 0.15, 0.1, 0.25],
    "fitness wearable": [0.75, 0.85, 0.1, 0.1]
}


def semantic_search(query):

    query_vector = query_vectors.get(query.lower())

    if query_vector is None:

        raise ValueError(
            "No demonstration vector is defined for this query."
        )

    results = []

    for document_id, product in enumerate(products):

        score = cosine_similarity(
            query_vector,
            product["vector"]
        )

        results.append(
            (document_id, score)
        )

    return sorted(
        results,
        key=lambda item: item[1],
        reverse=True
    )


# ------------------------------------------------------------
# 5. RECIPROCAL RANK FUSION
# ------------------------------------------------------------

def reciprocal_rank_fusion(
    result_lists,
    k=60
):

    fused_scores = {}

    for results in result_lists:

        for rank, (document_id, score) in enumerate(
            results,
            start=1
        ):

            fused_scores[document_id] = (
                fused_scores.get(document_id, 0) +
                1 / (k + rank)
            )

    return sorted(
        fused_scores.items(),
        key=lambda item: item[1],
        reverse=True
    )


# ------------------------------------------------------------
# 6. WEIGHTED SCORE FUSION
# ------------------------------------------------------------

def normalize_scores(results):

    if not results:
        return {}

    maximum = max(
        score
        for _, score in results
    )

    if maximum == 0:
        return {}

    return {
        document_id: score / maximum
        for document_id, score in results
    }


def weighted_fusion(
    lexical_results,
    semantic_results,
    lexical_weight=0.5,
    semantic_weight=0.5
):

    lexical_scores = normalize_scores(
        lexical_results
    )

    semantic_scores = normalize_scores(
        semantic_results
    )

    all_ids = (
        set(lexical_scores) |
        set(semantic_scores)
    )

    fused = {}

    for document_id in all_ids:

        fused[document_id] = (
            lexical_weight *
            lexical_scores.get(document_id, 0) +

            semantic_weight *
            semantic_scores.get(document_id, 0)
        )

    return sorted(
        fused.items(),
        key=lambda item: item[1],
        reverse=True
    )


# ------------------------------------------------------------
# 7. DISPLAY SEARCH RESULTS
# ------------------------------------------------------------

def display_results(title, results, top_k=5):

    print("\n" + title)
    print("-" * 65)

    for rank, (document_id, score) in enumerate(
        results[:top_k],
        start=1
    ):

        print(
            rank,
            "|",
            products[document_id]["name"],
            "| Score:",
            round(score, 5)
        )


# ------------------------------------------------------------
# 8. RUN SEARCH EXPERIMENTS
# ------------------------------------------------------------

print("\n1. LEXICAL, SEMANTIC AND HYBRID SEARCH")
print("-" * 65)

experiments = [
    ("mobile camera", "mobile camera"),
    ("gaming computer", "gaming computer"),
    ("wireless audio", "wireless audio"),
    ("fitness wearable", "fitness wearable")
]

for lexical_query, semantic_query in experiments:

    print("\nQuery:", lexical_query)

    lexical_results = bm25.search(
        lexical_query
    )

    semantic_results = semantic_search(
        semantic_query
    )

    rrf_results = reciprocal_rank_fusion(
        [
            lexical_results,
            semantic_results
        ]
    )

    weighted_results = weighted_fusion(
        lexical_results,
        semantic_results,
        lexical_weight=0.5,
        semantic_weight=0.5
    )

    display_results(
        "Lexical BM25 Results",
        lexical_results
    )

    display_results(
        "Semantic Vector Results",
        semantic_results
    )

    display_results(
        "Reciprocal Rank Fusion Results",
        rrf_results
    )

    display_results(
        "Weighted Fusion Results",
        weighted_results
    )


# ------------------------------------------------------------
# 9. FUSION WEIGHT EXPERIMENT
# ------------------------------------------------------------

print("\n2. WEIGHTED FUSION EXPERIMENT")
print("-" * 65)

query = "gaming computer"

lexical_results = bm25.search(query)

semantic_results = semantic_search(query)

weight_settings = [
    (0.8, 0.2),
    (0.5, 0.5),
    (0.2, 0.8)
]

for lexical_weight, semantic_weight in weight_settings:

    results = weighted_fusion(
        lexical_results,
        semantic_results,
        lexical_weight,
        semantic_weight
    )

    print(
        "\nLexical weight:",
        lexical_weight,
        "| Semantic weight:",
        semantic_weight
    )

    display_results(
        "Fused Results",
        results,
        top_k=3
    )


# ------------------------------------------------------------
# 10. SEARCH QUALITY EVALUATION
# ------------------------------------------------------------

print("\n3. SEARCH QUALITY EVALUATION")
print("-" * 65)


def precision_at_k(results, relevant_ids, k):

    selected = [
        document_id
        for document_id, score in results[:k]
    ]

    if not selected:
        return 0

    relevant_count = sum(
        1
        for document_id in selected
        if document_id in relevant_ids
    )

    return relevant_count / len(selected)


def reciprocal_rank(results, relevant_ids):

    for rank, (document_id, score) in enumerate(
        results,
        start=1
    ):

        if document_id in relevant_ids:

            return 1 / rank

    return 0


query = "gaming computer"

relevant_products = {
    2,
    3,
    6
}

lexical_results = bm25.search(query)

semantic_results = semantic_search(query)

hybrid_results = reciprocal_rank_fusion(
    [
        lexical_results,
        semantic_results
    ]
)

print(
    "Lexical Precision@3:",
    round(
        precision_at_k(
            lexical_results,
            relevant_products,
            3
        ),
        4
    )
)

print(
    "Semantic Precision@3:",
    round(
        precision_at_k(
            semantic_results,
            relevant_products,
            3
        ),
        4
    )
)

print(
    "Hybrid Precision@3:",
    round(
        precision_at_k(
            hybrid_results,
            relevant_products,
            3
        ),
        4
    )
)

print(
    "Hybrid Reciprocal Rank:",
    round(
        reciprocal_rank(
            hybrid_results,
            relevant_products
        ),
        4
    )
)


# ------------------------------------------------------------
# 11. CORRECTNESS TESTS
# ------------------------------------------------------------

print("\n4. CORRECTNESS TESTS")
print("-" * 65)

# Test 1: Tokenization.

assert tokenize("Gaming Laptop!") == [
    "gaming",
    "laptop"
]

print("Text tokenization test passed.")


# Test 2: BM25 retrieval.

assert len(
    bm25.search("gaming laptop")
) >= 1

print("BM25 lexical retrieval test passed.")


# Test 3: Cosine similarity.

assert abs(
    cosine_similarity(
        [1, 0],
        [1, 0]
    ) - 1.0
) < 1e-9

print("Cosine similarity test passed.")


# Test 4: Semantic result ordering.

semantic_results = semantic_search(
    "gaming computer"
)

semantic_scores = [
    score
    for _, score in semantic_results
]

assert semantic_scores == sorted(
    semantic_scores,
    reverse=True
)

print("Semantic ranking test passed.")


# Test 5: RRF scores.

rrf = reciprocal_rank_fusion(
    [
        [(0, 0.9), (1, 0.8)],
        [(1, 0.95), (0, 0.7)]
    ]
)

assert rrf[0][0] in [0, 1]

print("Reciprocal Rank Fusion test passed.")


# Test 6: Weighted fusion range.

weighted = weighted_fusion(
    [(0, 2.0), (1, 1.0)],
    [(1, 0.9), (0, 0.8)]
)

for document_id, score in weighted:

    assert 0 <= score <= 1

print("Weighted score fusion test passed.")


# Test 7: Evaluation metrics.

assert 0 <= precision_at_k(
    hybrid_results,
    relevant_products,
    3
) <= 1

assert 0 <= reciprocal_rank(
    hybrid_results,
    relevant_products
) <= 1

print("Search quality metric tests passed.")


# ------------------------------------------------------------
# 12. IMPORTANT LIMITATIONS
# ------------------------------------------------------------

print("\n5. IMPORTANT LIMITATIONS")
print("-" * 65)

print("BM25 uses exact lexical token matching.")
print("Semantic vectors are manually assigned demonstration vectors.")
print("A production system needs trained text embeddings.")
print("RRF combines ranking positions, not raw score magnitudes.")
print("Weighted fusion depends on score normalization.")
print("Search quality metrics depend on relevance labels.")


# ------------------------------------------------------------
# 13. SESSION SUMMARY
# ------------------------------------------------------------

print("\n6. SESSION SUMMARY")
print("-" * 65)

print("BM25 lexical retrieval completed.")
print("Semantic vector retrieval completed.")
print("Reciprocal Rank Fusion completed.")
print("Weighted score fusion completed.")
print("Search quality evaluation completed.")
print("Correctness tests completed.")


# ------------------------------------------------------------
# 14. SESSION COMPLETION
# ------------------------------------------------------------

print("\n" + "=" * 75)
print("SESSION 32 MODULE COMPLETED")
print("=" * 75)
