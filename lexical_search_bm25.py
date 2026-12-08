
import math
import re
from collections import Counter, defaultdict


# ============================================================
# SMART MARKETPLACE
# SESSION 31 - LEXICAL SEARCH AND BM25 RANKING
# ============================================================


# ------------------------------------------------------------
# 1. SAMPLE MARKETPLACE PRODUCTS
# ------------------------------------------------------------

products = [
    {
        "id": 1,
        "name": "Samsung Galaxy Smartphone",
        "description": "Android mobile phone with excellent camera and battery",
        "category": "Mobiles"
    },
    {
        "id": 2,
        "name": "Apple iPhone Smartphone",
        "description": "Premium smartphone with advanced camera",
        "category": "Mobiles"
    },
    {
        "id": 3,
        "name": "Dell Laptop Computer",
        "description": "Powerful laptop for programming and office work",
        "category": "Computers"
    },
    {
        "id": 4,
        "name": "HP Gaming Laptop",
        "description": "High performance laptop with gaming graphics",
        "category": "Computers"
    },
    {
        "id": 5,
        "name": "Wireless Bluetooth Headphones",
        "description": "Noise cancellation headphones with clear sound",
        "category": "Audio"
    },
    {
        "id": 6,
        "name": "Bluetooth Wireless Mouse",
        "description": "Computer mouse with wireless connectivity",
        "category": "Accessories"
    },
    {
        "id": 7,
        "name": "Mechanical Gaming Keyboard",
        "description": "RGB keyboard for gaming and typing",
        "category": "Accessories"
    },
    {
        "id": 8,
        "name": "Smart Watch",
        "description": "Fitness tracking watch with heart rate monitoring",
        "category": "Wearables"
    }
]


# ------------------------------------------------------------
# 2. TEXT PREPROCESSING
# ------------------------------------------------------------

def tokenize(text):

    text = text.lower()

    tokens = re.findall(r"[a-z0-9]+", text)

    return tokens


print("=" * 75)
print("SMART MARKETPLACE - SESSION 31")
print("LEXICAL SEARCH AND BM25 RANKING")
print("=" * 75)

print("\n1. TEXT PREPROCESSING")
print("-" * 65)

sample_text = "Samsung Galaxy Smartphone with 128GB Storage!"

print("Original text:", sample_text)
print("Tokens:", tokenize(sample_text))


# ------------------------------------------------------------
# 3. PREPARE DOCUMENTS
# ------------------------------------------------------------

documents = []

for product in products:

    document = (
        product["name"] + " " +
        product["description"] + " " +
        product["category"]
    )

    documents.append(tokenize(document))


# ------------------------------------------------------------
# 4. BUILD INVERTED INDEX
# ------------------------------------------------------------

print("\n2. INVERTED INDEX")
print("-" * 65)

inverted_index = defaultdict(list)

for document_id, tokens in enumerate(documents):

    term_counts = Counter(tokens)

    for term, frequency in term_counts.items():

        inverted_index[term].append(
            (document_id, frequency)
        )

print("Unique indexed terms:", len(inverted_index))

for term in ["smartphone", "laptop", "wireless"]:

    print(
        term,
        "->",
        inverted_index.get(term, [])
    )


# ------------------------------------------------------------
# 5. CALCULATE DOCUMENT STATISTICS
# ------------------------------------------------------------

N = len(documents)

document_lengths = [
    len(document)
    for document in documents
]

average_document_length = (
    sum(document_lengths) / N
)

print("\n3. DOCUMENT STATISTICS")
print("-" * 65)

print("Total documents:", N)

print(
    "Average document length:",
    round(average_document_length, 2)
)


# ------------------------------------------------------------
# 6. BM25 IMPLEMENTATION
# ------------------------------------------------------------

class BM25:

    def __init__(
        self,
        documents,
        k1=1.5,
        b=0.75
    ):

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
            if self.N else 0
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

    def score_document(self, query_terms, document_id):

        score = 0.0

        frequencies = self.term_frequencies[document_id]

        document_length = self.lengths[document_id]

        for term in query_terms:

            tf = frequencies.get(term, 0)

            if tf == 0:
                continue

            idf = self.idf(term)

            numerator = (
                tf * (self.k1 + 1)
            )

            denominator = (
                tf +
                self.k1 * (
                    1 - self.b +
                    self.b * (
                        document_length /
                        self.average_length
                    )
                )
            )

            score += idf * numerator / denominator

        return score

    def search(self, query, top_k=5):

        query_terms = tokenize(query)

        results = []

        for document_id in range(self.N):

            score = self.score_document(
                query_terms,
                document_id
            )

            if score > 0:

                results.append(
                    (document_id, score)
                )

        results.sort(
            key=lambda item: item[1],
            reverse=True
        )

        return results[:top_k]


bm25 = BM25(documents)


# ------------------------------------------------------------
# 7. SIMPLE KEYWORD BASELINE
# ------------------------------------------------------------

def keyword_search(query):

    query_terms = set(tokenize(query))

    results = []

    for document_id, document in enumerate(documents):

        document_terms = set(document)

        matches = len(
            query_terms & document_terms
        )

        if matches > 0:

            results.append(
                (document_id, matches)
            )

    results.sort(
        key=lambda item: item[1],
        reverse=True
    )

    return results


# ------------------------------------------------------------
# 8. SEARCH EXPERIMENT
# ------------------------------------------------------------

print("\n4. BM25 SEARCH EXPERIMENT")
print("-" * 65)

queries = [
    "smartphone camera",
    "gaming laptop",
    "wireless bluetooth",
    "computer programming",
    "fitness watch"
]

for query in queries:

    print("\nQuery:", query)

    results = bm25.search(query, top_k=3)

    for rank, (document_id, score) in enumerate(
        results,
        start=1
    ):

        print(
            rank,
            products[document_id]["name"],
            "| BM25:",
            round(score, 4)
        )


# ------------------------------------------------------------
# 9. KEYWORD VS BM25 COMPARISON
# ------------------------------------------------------------

print("\n5. KEYWORD SEARCH VS BM25")
print("-" * 65)

comparison_query = "gaming laptop"

print("Query:", comparison_query)

print("\nKeyword baseline:")

for document_id, score in keyword_search(comparison_query):

    print(
        products[document_id]["name"],
        "| Matching terms:",
        score
    )

print("\nBM25 ranking:")

for document_id, score in bm25.search(
    comparison_query,
    top_k=5
):

    print(
        products[document_id]["name"],
        "| BM25 score:",
        round(score, 4)
    )


# ------------------------------------------------------------
# 10. TERM FREQUENCY AND IDF
# ------------------------------------------------------------

print("\n6. TERM FREQUENCY AND IDF")
print("-" * 65)

test_term = "laptop"

print("Term:", test_term)
print("Document frequency:",
      bm25.document_frequency[test_term])

print("IDF:", round(bm25.idf(test_term), 4))

for document_id, frequency in enumerate(
    bm25.term_frequencies
):

    if frequency[test_term] > 0:

        print(
            products[document_id]["name"],
            "| TF:",
            frequency[test_term],
            "| Length:",
            bm25.lengths[document_id]
        )


# ------------------------------------------------------------
# 11. CORRECTNESS TESTS
# ------------------------------------------------------------

print("\n7. CORRECTNESS TESTS")
print("-" * 65)

# Test 1: Tokenization.

assert tokenize("Hello World!") == ["hello", "world"]

print("Text tokenization test passed.")


# Test 2: Inverted index.

assert "smartphone" in inverted_index

print("Inverted index construction test passed.")


# Test 3: Document statistics.

assert N == len(products)

assert average_document_length > 0

print("Document statistics test passed.")


# Test 4: IDF must be positive.

assert bm25.idf("laptop") > 0

print("IDF calculation test passed.")


# Test 5: BM25 should find laptop documents.

laptop_results = bm25.search("laptop", top_k=5)

assert len(laptop_results) >= 2

print("BM25 laptop retrieval test passed.")


# Test 6: Highest result for gaming laptop
# should be one of the gaming laptop products.

gaming_results = bm25.search(
    "gaming laptop",
    top_k=3
)

assert len(gaming_results) > 0

top_product = products[gaming_results[0][0]]["name"]

assert "Laptop" in top_product

print("BM25 relevance ranking test passed.")


# Test 7: Unknown query should return no results.

assert bm25.search("unknowntermxyz") == []

print("Unknown query handling test passed.")


# Test 8: Search results should be sorted.

scores = [
    score
    for _, score in bm25.search(
        "wireless bluetooth",
        top_k=5
    )
]

assert scores == sorted(scores, reverse=True)

print("BM25 descending score ordering test passed.")


# ------------------------------------------------------------
# 12. SESSION SUMMARY
# ------------------------------------------------------------

print("\n8. SESSION SUMMARY")
print("-" * 65)

print("Text preprocessing completed.")
print("Inverted index created.")
print("Document statistics calculated.")
print("BM25 ranking implemented.")
print("Keyword baseline compared.")
print("Search correctness tests completed.")


# ------------------------------------------------------------
# 13. SESSION COMPLETION
# ------------------------------------------------------------

print("\n" + "=" * 75)
print("SESSION 31 MODULE COMPLETED")
print("=" * 75)
