
import hashlib
import re
import itertools


# ==========================================================
# SMART MARKETPLACE
# SESSION 17 - DUPLICATE PRODUCT DETECTION
# MINHASH, LSH AND SIMHASH
# ==========================================================


# ----------------------------------------------------------
# 1. SAMPLE PRODUCT DATA
# ----------------------------------------------------------

def create_product_data():

    products = {

        "P1": "HP laptop 15 inch 8GB RAM 512GB SSD silver color",

        "P2": "HP laptop 15 inch 8GB RAM 512GB SSD silver colour",

        "P3": "Dell laptop 16GB RAM 1TB SSD black color",

        "P4": "Samsung wireless bluetooth headphones noise cancellation",

        "P5": "Samsung wireless bluetooth headphone with noise cancelling",

        "P6": "Boat wired earphones with microphone black color",

        "P7": "Nike running shoes comfortable lightweight sports footwear",

        "P8": "Nike lightweight comfortable running shoes for sports",

        "P9": "Adidas football shoes outdoor sports footwear",

        "P10": "Wooden office chair adjustable height comfortable back support",

        "P11": "Adjustable wooden office chair with comfortable back support",

        "P12": "Plastic dining chair lightweight white color",

        "P13": "Stainless steel water bottle 1 litre leak proof",

        "P14": "Leak proof stainless steel water bottle one litre",

        "P15": "Glass water bottle transparent 750 ml"
    }

    # Known duplicate pairs used for evaluation.
    true_duplicate_pairs = {
        ("P1", "P2"),
        ("P4", "P5"),
        ("P7", "P8"),
        ("P10", "P11"),
        ("P13", "P14")
    }

    return products, true_duplicate_pairs


# ----------------------------------------------------------
# 2. TEXT SHINGLES
# ----------------------------------------------------------

def create_shingles(text, shingle_size=3):

    # Convert text to lowercase.
    text = text.lower()

    # Extract words.
    words = re.findall(r"[a-z0-9]+", text)

    # Create groups of consecutive words.
    shingles = set()

    if len(words) < shingle_size:
        return {" ".join(words)}

    for i in range(len(words) - shingle_size + 1):

        shingle = " ".join(
            words[i:i + shingle_size]
        )

        shingles.add(shingle)

    return shingles


# ----------------------------------------------------------
# 3. EXACT JACCARD SIMILARITY
# ----------------------------------------------------------

def jaccard_similarity(set_a, set_b):

    if not set_a and not set_b:
        return 1.0

    union = set_a | set_b

    intersection = set_a & set_b

    if not union:
        return 0.0

    return len(intersection) / len(union)


# ----------------------------------------------------------
# 4. MINHASH
# ----------------------------------------------------------

class MinHash:

    def __init__(self, num_hashes=64):

        self.num_hashes = num_hashes

    # Generate a stable hash value.
    def hash_value(self, text, seed):

        combined = str(seed) + ":" + text

        hashed = hashlib.sha256(
            combined.encode("utf-8")
        ).digest()

        return int.from_bytes(
            hashed[:8],
            byteorder="big"
        )

    # Generate MinHash signature.
    def signature(self, shingles):

        if not shingles:
            return [0] * self.num_hashes

        result = []

        for seed in range(self.num_hashes):

            minimum = min(
                self.hash_value(shingle, seed)
                for shingle in shingles
            )

            result.append(minimum)

        return result

    # Estimate similarity from signatures.
    def estimate_similarity(self, signature_a, signature_b):

        matches = 0

        for a, b in zip(signature_a, signature_b):

            if a == b:
                matches += 1

        return matches / self.num_hashes


# ----------------------------------------------------------
# 5. LOCALITY SENSITIVE HASHING
# ----------------------------------------------------------

class LocalitySensitiveHashing:

    def __init__(self, bands=16, rows=4):

        self.bands = bands
        self.rows = rows

        self.buckets = {}

    # Insert a product signature into buckets.
    def insert(self, product_id, signature):

        for band in range(self.bands):

            start = band * self.rows

            end = start + self.rows

            band_values = tuple(
                signature[start:end]
            )

            key = (band, band_values)

            if key not in self.buckets:

                self.buckets[key] = set()

            self.buckets[key].add(product_id)

    # Generate possible duplicate pairs.
    def get_candidates(self):

        candidates = set()

        for bucket in self.buckets.values():

            if len(bucket) < 2:
                continue

            for pair in itertools.combinations(
                sorted(bucket), 2
            ):

                candidates.add(pair)

        return candidates


# ----------------------------------------------------------
# 6. SIMHASH
# ----------------------------------------------------------

def generate_simhash(text, bits=64):

    words = re.findall(
        r"[a-z0-9]+",
        text.lower()
    )

    vector = [0] * bits

    for word in words:

        hashed = hashlib.sha256(
            word.encode("utf-8")
        ).digest()

        value = int.from_bytes(
            hashed[:8],
            byteorder="big"
        )

        for i in range(bits):

            bit = (value >> i) & 1

            if bit == 1:
                vector[i] += 1
            else:
                vector[i] -= 1

    fingerprint = 0

    for i in range(bits):

        if vector[i] >= 0:

            fingerprint |= (1 << i)

    return fingerprint


# ----------------------------------------------------------
# 7. HAMMING DISTANCE
# ----------------------------------------------------------

def hamming_distance(hash_a, hash_b):

    difference = hash_a ^ hash_b

    return difference.bit_count()


# ----------------------------------------------------------
# 8. PRECISION AND RECALL
# ----------------------------------------------------------

def evaluate_detection(candidates, true_pairs):

    true_positives = len(
        candidates & true_pairs
    )

    false_positives = len(
        candidates - true_pairs
    )

    false_negatives = len(
        true_pairs - candidates
    )

    if true_positives + false_positives == 0:
        precision = 0.0
    else:
        precision = (
            true_positives
            / (true_positives + false_positives)
        )

    if true_positives + false_negatives == 0:
        recall = 0.0
    else:
        recall = (
            true_positives
            / (true_positives + false_negatives)
        )

    return (
        true_positives,
        false_positives,
        false_negatives,
        precision,
        recall
    )


# ----------------------------------------------------------
# 9. MAIN PROGRAM
# ----------------------------------------------------------

if __name__ == "__main__":

    print("=" * 70)

    print("SMART MARKETPLACE - SESSION 17")

    print("DUPLICATE PRODUCT DETECTION")

    print("MINHASH, LSH AND SIMHASH")

    print("=" * 70)

    # Load sample products.
    products, true_pairs = create_product_data()

    print("\n1. PRODUCT CATALOGUE")

    print("-" * 60)

    print("Total products:", len(products))

    for product_id, description in products.items():

        print(product_id, ":", description)

    # Create shingles.
    print("\n2. TEXT SHINGLE GENERATION")

    print("-" * 60)

    shingles = {}

    for product_id, description in products.items():

        shingles[product_id] = create_shingles(
            description,
            shingle_size=3
        )

    print("Shingles generated for all products.")

    print("Example P1 shingles:")

    print(sorted(shingles["P1"]))

    # Exact similarity for known duplicate pairs.
    print("\n3. EXACT JACCARD SIMILARITY")

    print("-" * 60)

    for pair in sorted(true_pairs):

        first, second = pair

        similarity = jaccard_similarity(
            shingles[first],
            shingles[second]
        )

        print(
            first,
            "and",
            second,
            ":",
            f"{similarity:.3f}"
        )

    # Generate MinHash signatures.
    print("\n4. MINHASH SIGNATURE GENERATION")

    print("-" * 60)

    minhash = MinHash(num_hashes=64)

    signatures = {}

    for product_id in products:

        signatures[product_id] = minhash.signature(
            shingles[product_id]
        )

    print("MinHash signatures generated.")

    print("Number of hash functions:", minhash.num_hashes)

    # Compare MinHash with exact Jaccard.
    print("\n5. MINHASH SIMILARITY ESTIMATION")

    print("-" * 60)

    for pair in sorted(true_pairs):

        first, second = pair

        exact = jaccard_similarity(
            shingles[first],
            shingles[second]
        )

        estimated = minhash.estimate_similarity(
            signatures[first],
            signatures[second]
        )

        print(
            first,
            "and",
            second,
            "| Exact:",
            f"{exact:.3f}",
            "| MinHash:",
            f"{estimated:.3f}"
        )

    # Run LSH.
    print("\n6. LOCALITY SENSITIVE HASHING")

    print("-" * 60)

    lsh = LocalitySensitiveHashing(
        bands=16,
        rows=4
    )

    for product_id, signature in signatures.items():

        lsh.insert(product_id, signature)

    lsh_candidates = lsh.get_candidates()

    print("LSH bands:", lsh.bands)

    print("Rows per band:", lsh.rows)

    print("Candidate duplicate pairs:", len(lsh_candidates))

    for pair in sorted(lsh_candidates):

        print(pair[0], "<->", pair[1])

    # Evaluate LSH.
    print("\n7. LSH EVALUATION")

    print("-" * 60)

    results = evaluate_detection(
        lsh_candidates,
        true_pairs
    )

    tp, fp, fn, precision, recall = results

    print("True positives:", tp)

    print("False positives:", fp)

    print("False negatives:", fn)

    print("Precision:", f"{precision:.2f}")

    print("Recall:", f"{recall:.2f}")

    # Run SimHash.
    print("\n8. SIMHASH FINGERPRINT GENERATION")

    print("-" * 60)

    simhash_values = {}

    for product_id, description in products.items():

        simhash_values[product_id] = generate_simhash(
            description
        )

    print("SimHash fingerprints generated.")

    # Compare all possible product pairs.
    print("\n9. SIMHASH DUPLICATE CANDIDATES")

    print("-" * 60)

    simhash_threshold = 12

    simhash_candidates = set()

    for first, second in itertools.combinations(
        sorted(products.keys()), 2
    ):

        distance = hamming_distance(
            simhash_values[first],
            simhash_values[second]
        )

        if distance <= simhash_threshold:

            simhash_candidates.add(
                (first, second)
            )

            print(
                first,
                "<->",
                second,
                "| Hamming distance:",
                distance
            )

    # Evaluate SimHash.
    print("\n10. SIMHASH EVALUATION")

    print("-" * 60)

    results = evaluate_detection(
        simhash_candidates,
        true_pairs
    )

    tp, fp, fn, precision, recall = results

    print("True positives:", tp)

    print("False positives:", fp)

    print("False negatives:", fn)

    print("Precision:", f"{precision:.2f}")

    print("Recall:", f"{recall:.2f}")

    # Correctness checks.
    print("\n11. CORRECTNESS TESTS")

    print("-" * 60)

    assert len(shingles) == len(products)

    assert len(signatures) == len(products)

    assert all(
        len(signature) == 64
        for signature in signatures.values()
    )

    assert jaccard_similarity(
        {"apple", "phone"},
        {"apple", "phone"}
    ) == 1.0

    assert hamming_distance(
        0b1010,
        0b1000
    ) == 1

    print("Shingle generation test passed.")

    print("MinHash signature test passed.")

    print("Jaccard similarity test passed.")

    print("Hamming distance test passed.")

    print("LSH candidate generation completed.")

    print("Precision and recall calculations completed.")

    print("\n" + "=" * 70)

    print("SESSION 17 MODULE COMPLETED")

    print("=" * 70)
