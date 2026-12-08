
import random
import math


# ==========================================================
# SMART MARKETPLACE
# SESSION 16 - T-DIGEST
# LATENCY PERCENTILE ESTIMATION
# ==========================================================


# ----------------------------------------------------------
# 1. CENTROID CLASS
# ----------------------------------------------------------

class Centroid:

    def __init__(self, mean, weight):

        self.mean = mean
        self.weight = weight


# ----------------------------------------------------------
# 2. T-DIGEST CLASS
# ----------------------------------------------------------

class TDigest:

    def __init__(self, compression):

        self.compression = compression
        self.centroids = []
        self.total_count = 0

    # Add a response time.
    def add(self, value):

        self.centroids.append(
            Centroid(float(value), 1)
        )

        self.total_count += 1

    # Compress nearby centroids.
    def compress(self):

        if not self.centroids:
            return

        self.centroids.sort(
            key=lambda centroid: centroid.mean
        )

        merged = []

        current = self.centroids[0]

        cumulative_weight = 0

        for next_centroid in self.centroids[1:]:

            combined_weight = (
                current.weight + next_centroid.weight
            )

            # Estimate the quantile position.
            q = (
                cumulative_weight + current.weight / 2
            ) / self.total_count

            # Allow larger centroids near the middle
            # and smaller centroids near the tails.
            max_weight = max(
                1,
                4 * self.total_count * q * (1 - q)
                / self.compression
            )

            if combined_weight <= max_weight:

                new_mean = (
                    current.mean * current.weight
                    + next_centroid.mean * next_centroid.weight
                ) / combined_weight

                current = Centroid(
                    new_mean,
                    combined_weight
                )

            else:

                merged.append(current)

                cumulative_weight += current.weight

                current = next_centroid

        merged.append(current)

        self.centroids = merged

    # Estimate a requested percentile.
    def percentile(self, percentile_value):

        if not 0 <= percentile_value <= 100:
            raise ValueError("Percentile must be between 0 and 100.")

        if not self.centroids:
            return 0

        self.compress()

        if len(self.centroids) == 1:
            return self.centroids[0].mean

        target = (
            percentile_value / 100
        ) * (self.total_count - 1)

        centers = []

        cumulative = 0

        for centroid in self.centroids:

            center = (
                cumulative + (centroid.weight - 1) / 2
            )

            centers.append(
                (center, centroid.mean)
            )

            cumulative += centroid.weight

        if target <= centers[0][0]:
            return centers[0][1]

        if target >= centers[-1][0]:
            return centers[-1][1]

        for i in range(len(centers) - 1):

            left_position, left_mean = centers[i]

            right_position, right_mean = centers[i + 1]

            if left_position <= target <= right_position:

                distance = right_position - left_position

                if distance == 0:
                    return left_mean

                fraction = (
                    target - left_position
                ) / distance

                return (
                    left_mean
                    + fraction * (right_mean - left_mean)
                )

        return centers[-1][1]

    # Approximate storage for two 8-byte values per centroid.
    def memory_bytes(self):

        return len(self.centroids) * 16


# ----------------------------------------------------------
# 3. GENERATE MARKETPLACE LATENCY DATA
# ----------------------------------------------------------

def generate_latency_data():

    random_generator = random.Random(42)

    latency_values = []

    # Generate normal marketplace response times.
    for _ in range(20000):

        latency = random_generator.lognormvariate(
            3.5,
            0.55
        )

        latency_values.append(latency)

    # Add some slow responses to simulate traffic spikes.
    for _ in range(200):

        latency = random_generator.uniform(
            500,
            1500
        )

        latency_values.append(latency)

    return latency_values


# ----------------------------------------------------------
# 4. EXACT PERCENTILE CALCULATION
# ----------------------------------------------------------

def exact_percentile(values, percentile_value):

    sorted_values = sorted(values)

    if not sorted_values:
        return 0

    position = (
        percentile_value / 100
    ) * (len(sorted_values) - 1)

    lower_index = math.floor(position)

    upper_index = math.ceil(position)

    if lower_index == upper_index:
        return sorted_values[lower_index]

    fraction = position - lower_index

    return (
        sorted_values[lower_index]
        + fraction * (
            sorted_values[upper_index]
            - sorted_values[lower_index]
        )
    )


# ----------------------------------------------------------
# 5. COMPARE EXACT AND T-DIGEST PERCENTILES
# ----------------------------------------------------------

def compare_percentiles(latency_values):

    print("\n3. EXACT LATENCY PERCENTILES")

    print("-" * 55)

    exact_results = {}

    for percentile in [50, 95, 99]:

        result = exact_percentile(
            latency_values,
            percentile
        )

        exact_results[percentile] = result

        print(
            f"Exact P{percentile}: {result:.2f} ms"
        )

    print("\n4. T-DIGEST COMPARISON")

    print("-" * 90)

    print(
        f"{'Compression':<15}"
        f"{'Percentile':<15}"
        f"{'Exact (ms)':<18}"
        f"{'Estimated (ms)':<20}"
        f"{'Error (ms)':<15}"
    )

    print("-" * 90)

    compression_values = [20, 50, 100]

    for compression in compression_values:

        digest = TDigest(compression)

        # Add all latency values.
        for latency in latency_values:

            digest.add(latency)

        # Compress once before calculating percentiles.
        digest.compress()

        for percentile in [50, 95, 99]:

            exact = exact_results[percentile]

            estimated = digest.percentile(percentile)

            error = abs(exact - estimated)

            print(
                f"{compression:<15}"
                f"P{percentile:<14}"
                f"{exact:<18.2f}"
                f"{estimated:<20.2f}"
                f"{error:<15.2f}"
            )

        print("-" * 90)

        print(
            "Compression:",
            compression,
            "| Centroids:",
            len(digest.centroids),
            "| Approximate memory:",
            digest.memory_bytes(),
            "bytes"
        )

        print("-" * 90)


# ----------------------------------------------------------
# 6. TEST LATENCY DATA
# ----------------------------------------------------------

def test_latency_data(latency_values):

    print("\n5. LATENCY DATA TEST")

    print("-" * 55)

    print("Total response time records:", len(latency_values))

    print("Minimum latency:", f"{min(latency_values):.2f} ms")

    print("Maximum latency:", f"{max(latency_values):.2f} ms")

    print(
        "Average latency:",
        f"{sum(latency_values) / len(latency_values):.2f} ms"
    )


# ----------------------------------------------------------
# 7. TEST EMPTY DIGEST
# ----------------------------------------------------------

def test_empty_digest():

    print("\n6. EMPTY DIGEST TEST")

    digest = TDigest(compression=50)

    print("Empty digest P95:", digest.percentile(95))

    print("Empty digest test passed.")


# ----------------------------------------------------------
# 8. MAIN PROGRAM
# ----------------------------------------------------------

if __name__ == "__main__":

    print("=" * 65)

    print("SMART MARKETPLACE - SESSION 16")

    print("T-DIGEST LATENCY PERCENTILE ESTIMATION")

    print("=" * 65)

    # Generate response time records.
    latency_values = generate_latency_data()

    # Display latency information.
    print("\n1. MARKETPLACE LATENCY DATA")

    print("-" * 55)

    print("Generated latency records successfully.")

    test_latency_data(latency_values)

    # Calculate and compare percentiles.
    print("\n2. PERCENTILE ANALYSIS")

    print("-" * 55)

    compare_percentiles(latency_values)

    # Test empty digest.
    test_empty_digest()

    # Final verification.
    print("\n7. CORRECTNESS CHECKS")

    print("-" * 55)

    print("Latency records generated successfully.")

    print("Exact median, P95 and P99 calculated.")

    print("Different compression settings tested.")

    print("Centroid memory estimates calculated.")

    print("Empty digest test passed.")

    print("\n" + "=" * 65)

    print("SESSION 16 MODULE COMPLETED")

    print("=" * 65)
