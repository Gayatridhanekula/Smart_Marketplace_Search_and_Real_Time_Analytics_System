
# ================================================================
# SMART MARKETPLACE SEARCH AND REAL-TIME ANALYTICS SYSTEM
# SESSION 35 - DISTRIBUTED RETRIEVAL AND EVALUATION DESIGN
# ================================================================

import random
import time
import math


# ------------------------------------------------
# 1. SAMPLE MARKETPLACE CATALOGUE
# ------------------------------------------------

products = [
    {"id": 1, "name": "Laptop", "price": 50000, "score": 0.95},
    {"id": 2, "name": "Gaming Laptop", "price": 75000, "score": 0.90},
    {"id": 3, "name": "Mobile Phone", "price": 20000, "score": 0.85},
    {"id": 4, "name": "Laptop Cooling Pad", "price": 1500, "score": 0.80},
    {"id": 5, "name": "Wireless Headphones", "price": 2500, "score": 0.75},
    {"id": 6, "name": "Computer Mouse", "price": 800, "score": 0.70},
    {"id": 7, "name": "Laptop Backpack", "price": 1800, "score": 0.65},
    {"id": 8, "name": "Mechanical Keyboard", "price": 3000, "score": 0.60},
    {"id": 9, "name": "Desktop Computer", "price": 60000, "score": 0.55},
    {"id": 10, "name": "Monitor", "price": 12000, "score": 0.50},
    {"id": 11, "name": "Tablet", "price": 25000, "score": 0.45},
    {"id": 12, "name": "Laptop Stand", "price": 1200, "score": 0.40}
]


# ------------------------------------------------
# 2. SHARD PARTITIONING
# ------------------------------------------------

def create_shards(catalogue, number_of_shards):

    if number_of_shards <= 0:
        raise ValueError("Number of shards must be positive.")

    shards = [[] for _ in range(number_of_shards)]

    for product in catalogue:

        shard_number = product["id"] % number_of_shards

        shards[shard_number].append(product)

    return shards


# ------------------------------------------------
# 3. SEARCH INSIDE ONE SHARD
# ------------------------------------------------

def search_shard(shard, query):

    query = query.lower().strip()

    results = []

    for product in shard:

        if query in product["name"].lower():

            results.append({
                "product": product,
                "score": product["score"]
            })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results


# ------------------------------------------------
# 4. DISTRIBUTED FAN-OUT SEARCH
# ------------------------------------------------

def distributed_search(shards, query):

    start = time.perf_counter()

    all_results = []

    for shard_number, shard in enumerate(shards):

        shard_results = search_shard(shard, query)

        print(
            "Shard", shard_number,
            "returned", len(shard_results), "results"
        )

        all_results.extend(shard_results)

    # Merge results from all shards.
    all_results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    elapsed = time.perf_counter() - start

    return all_results, elapsed


# ------------------------------------------------
# 5. SINGLE CATALOGUE REFERENCE SEARCH
# ------------------------------------------------

def reference_search(catalogue, query):

    results = []

    for product in catalogue:

        if query.lower().strip() in product["name"].lower():

            results.append({
                "product": product,
                "score": product["score"]
            })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results


# ------------------------------------------------
# 6. REPLICA SIMULATION
# ------------------------------------------------

class ShardReplica:

    def __init__(self, replica_id, data):

        self.replica_id = replica_id
        self.data = data
        self.available = True

    def search(self, query):

        if not self.available:

            raise ConnectionError(
                "Replica " + str(self.replica_id) + " is unavailable."
            )

        return search_shard(self.data, query)


class ReplicatedShard:

    def __init__(self, shard_id, data):

        self.shard_id = shard_id

        self.replicas = [
            ShardReplica("Primary", data),
            ShardReplica("Backup", list(data))
        ]

    def search(self, query):

        for replica in self.replicas:

            try:

                result = replica.search(query)

                print(
                    "Shard", self.shard_id,
                    "served by", replica.replica_id
                )

                return result

            except ConnectionError:

                print(
                    replica.replica_id,
                    "failed. Trying backup..."
                )

        raise ConnectionError(
            "All replicas failed for shard " + str(self.shard_id)
        )


# ------------------------------------------------
# 7. DISTRIBUTED REPLICA SEARCH
# ------------------------------------------------

def replicated_distributed_search(shards, query):

    all_results = []

    for shard_number, shard in enumerate(shards):

        result = shard.search(query)

        all_results.extend(result)

    all_results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return all_results


# ------------------------------------------------
# 8. MEAN RECIPROCAL RANK
# ------------------------------------------------

def mean_reciprocal_rank(rankings, relevance):

    reciprocal_ranks = []

    for ranking, relevant_ids in zip(rankings, relevance):

        reciprocal_rank = 0.0

        for position, product_id in enumerate(ranking, start=1):

            if product_id in relevant_ids:

                reciprocal_rank = 1.0 / position
                break

        reciprocal_ranks.append(reciprocal_rank)

    if not reciprocal_ranks:
        return 0.0

    return sum(reciprocal_ranks) / len(reciprocal_ranks)


# ------------------------------------------------
# 9. NORMALIZED DISCOUNTED CUMULATIVE GAIN
# ------------------------------------------------

def dcg(relevance_scores):

    total = 0.0

    for position, score in enumerate(relevance_scores, start=1):

        total += (
            (2 ** score - 1) /
            math.log2(position + 1)
        )

    return total


def ndcg(ranking, relevance):

    actual_scores = [
        relevance.get(product_id, 0)
        for product_id in ranking
    ]

    ideal_scores = sorted(
        relevance.values(),
        reverse=True
    )

    actual_dcg = dcg(actual_scores)
    ideal_dcg = dcg(ideal_scores)

    if ideal_dcg == 0:
        return 0.0

    return actual_dcg / ideal_dcg


# ------------------------------------------------
# 10. SHARDING EXPERIMENT
# ------------------------------------------------

def sharding_experiment():

    print("\n1. SHARDING AND FAN-OUT EXPERIMENT")
    print("=" * 75)

    shards = create_shards(products, 3)

    for index, shard in enumerate(shards):

        print("\nShard:", index)

        for product in shard:
            print(
                product["id"],
                product["name"]
            )

    print("\nSearching all shards...")

    distributed_results, elapsed = distributed_search(
        shards,
        "laptop"
    )

    reference_results = reference_search(
        products,
        "laptop"
    )

    distributed_ids = [
        item["product"]["id"]
        for item in distributed_results
    ]

    reference_ids = [
        item["product"]["id"]
        for item in reference_results
    ]

    assert distributed_ids == reference_ids

    print("\nDistributed search matches reference search.")

    print(
        "Distributed search time:",
        round(elapsed * 1000, 6),
        "milliseconds"
    )

    return shards


# ------------------------------------------------
# 11. REPLICA FAILURE EXPERIMENT
# ------------------------------------------------

def replica_failure_experiment(shards):

    print("\n2. REPLICA FAILURE AND FAILOVER")
    print("=" * 75)

    replicated_shards = []

    for index, shard in enumerate(shards):

        replicated_shards.append(
            ReplicatedShard(index, shard)
        )

    # Simulate primary replica failure.
    replicated_shards[0].replicas[0].available = False

    print("\nPrimary replica of shard 0 disabled.")

    results = replicated_distributed_search(
        replicated_shards,
        "laptop"
    )

    reference = reference_search(products, "laptop")

    result_ids = [
        item["product"]["id"]
        for item in results
    ]

    reference_ids = [
        item["product"]["id"]
        for item in reference
    ]

    assert result_ids == reference_ids

    print("\nBackup replica successfully served the request.")
    print("Replica failure test passed.")


# ------------------------------------------------
# 12. RANKING METRIC EXPERIMENT
# ------------------------------------------------

def ranking_metric_experiment():

    print("\n3. MRR AND NDCG EVALUATION")
    print("=" * 75)

    rankings = [
        [1, 2, 3, 4],
        [3, 2, 1, 5],
        [6, 4, 2, 1]
    ]

    relevant_products = [
        {1, 3},
        {2},
        {4, 6}
    ]

    mrr_score = mean_reciprocal_rank(
        rankings,
        relevant_products
    )

    print("Mean Reciprocal Rank:", round(mrr_score, 4))

    relevance_scores = {
        1: 3,
        2: 2,
        3: 1,
        4: 0,
        5: 0
    }

    example_ranking = [1, 2, 3, 4, 5]

    ndcg_score = ndcg(
        example_ranking,
        relevance_scores
    )

    print("NDCG:", round(ndcg_score, 4))

    print("\nRanking metrics calculated successfully.")


# ------------------------------------------------
# 13. RANDOMIZED A/B EXPERIMENT
# ------------------------------------------------

def ab_experiment():

    print("\n4. RANDOMIZED A/B EXPERIMENT")
    print("=" * 75)

    random.seed(42)

    users = list(range(1, 1001))

    group_a = []
    group_b = []

    for user in users:

        if random.random() < 0.5:
            group_a.append(user)
        else:
            group_b.append(user)

    print("Control group users:", len(group_a))
    print("Treatment group users:", len(group_b))

    # Simulated clicks, not real customer observations.
    clicks_a = sum(
        random.random() < 0.10
        for _ in group_a
    )

    clicks_b = sum(
        random.random() < 0.12
        for _ in group_b
    )

    rate_a = clicks_a / len(group_a)
    rate_b = clicks_b / len(group_b)

    print("\nSIMULATED EXPERIMENT RESULTS")

    print("Control clicks:", clicks_a)
    print("Treatment clicks:", clicks_b)

    print("Control click rate:", round(rate_a * 100, 2), "%")
    print("Treatment click rate:", round(rate_b * 100, 2), "%")

    print(
        "Observed difference:",
        round((rate_b - rate_a) * 100, 2),
        "percentage points"
    )

    print("\nThese are simulated results, not real user evidence.")


# ------------------------------------------------
# 14. CORRECTNESS TESTS
# ------------------------------------------------

def correctness_tests():

    print("\n5. CORRECTNESS TESTS")
    print("=" * 75)

    # Test 1: All products assigned to shards.

    shards = create_shards(products, 3)

    total_products = sum(
        len(shard) for shard in shards
    )

    assert total_products == len(products)

    print("Shard partitioning test passed.")

    # Test 2: No duplicate product IDs across shards.

    all_ids = [
        product["id"]
        for shard in shards
        for product in shard
    ]

    assert len(all_ids) == len(set(all_ids))

    print("No duplicate products across shards test passed.")

    # Test 3: Sharded result equals reference result.

    distributed, _ = distributed_search(shards, "laptop")

    reference = reference_search(products, "laptop")

    distributed_ids = [
        item["product"]["id"]
        for item in distributed
    ]

    reference_ids = [
        item["product"]["id"]
        for item in reference
    ]

    assert distributed_ids == reference_ids

    print("Shard merge correctness test passed.")

    # Test 4: MRR calculation.

    test_rankings = [[10, 20, 30], [40, 50, 60]]

    test_relevance = [{20}, {40}]

    score = mean_reciprocal_rank(
        test_rankings,
        test_relevance
    )

    expected = (0.5 + 1.0) / 2

    assert abs(score - expected) < 1e-9

    print("MRR calculation test passed.")

    # Test 5: NDCG perfect ranking.

    relevance = {
        1: 3,
        2: 2,
        3: 1
    }

    perfect_ranking = [1, 2, 3]

    score = ndcg(perfect_ranking, relevance)

    assert abs(score - 1.0) < 1e-9

    print("NDCG perfect ranking test passed.")

    # Test 6: Replica failover.

    replicated = [
        ReplicatedShard(index, shard)
        for index, shard in enumerate(shards)
    ]

    replicated[0].replicas[0].available = False

    result = replicated_distributed_search(
        replicated,
        "laptop"
    )

    result_ids = [
        item["product"]["id"]
        for item in result
    ]

    assert result_ids == reference_ids

    print("Replica failover correctness test passed.")

    # Test 7: All replicas failed.

    failed_shard = ReplicatedShard(99, [])

    failed_shard.replicas[0].available = False
    failed_shard.replicas[1].available = False

    try:

        failed_shard.search("laptop")

        assert False, "Expected replica failure."

    except ConnectionError:

        print("All-replicas-failed handling test passed.")

    print("\nAll correctness tests passed.")


# ------------------------------------------------
# 15. MAIN PROGRAM
# ------------------------------------------------

def main():

    print("=" * 75)
    print("SMART MARKETPLACE")
    print("SESSION 35 - DISTRIBUTED RETRIEVAL AND EVALUATION")
    print("=" * 75)

    shards = sharding_experiment()

    replica_failure_experiment(shards)

    ranking_metric_experiment()

    ab_experiment()

    correctness_tests()

    print("\n" + "=" * 75)
    print("SESSION 35 MODULE COMPLETED")
    print("=" * 75)


if __name__ == "__main__":
    main()
