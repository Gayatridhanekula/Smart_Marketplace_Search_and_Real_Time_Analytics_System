
import time

from baseline_search import baseline_search
from optimized_search import optimized_search

# ==========================================
# SEARCH PERFORMANCE COMPARISON
# ==========================================

print("=" * 55)
print("SMART MARKETPLACE - SEARCH PERFORMANCE COMPARISON")
print("=" * 55)

search_query = input("Enter product search: ")

# Run baseline search
baseline_results, baseline_time, baseline_total = baseline_search(
    search_query
)

# Run optimized search
optimized_results, optimized_time, optimized_total = optimized_search(
    search_query
)

# Display comparison
print("\nSEARCH PERFORMANCE RESULTS")
print("-" * 55)

print("Search Query:", search_query)

print("\nBASELINE SEARCH")
print("Products scanned:", baseline_total)
print("Matching products:", len(baseline_results))
print("Response Time: {:.4f} ms".format(baseline_time))

print("\nOPTIMIZED SEARCH")
print("Products in database:", optimized_total)
print("Matching products:", len(optimized_results))
print("Response Time: {:.4f} ms".format(optimized_time))

print("\nPERFORMANCE COMPARISON")
print("-" * 55)

if baseline_time > 0 and optimized_time > 0:

    speedup = baseline_time / optimized_time

    print("Baseline Time: {:.4f} ms".format(baseline_time))
    print("Optimized Time: {:.4f} ms".format(optimized_time))
    print("Speedup: {:.2f}x".format(speedup))

    if optimized_time < baseline_time:
        print("Result: Optimized search was faster.")
    elif optimized_time > baseline_time:
        print("Result: Baseline search was faster in this run.")
    else:
        print("Result: Both searches took the same time.")

else:
    print("Unable to calculate performance comparison.")

print("\n" + "=" * 55)
print("COMPARISON COMPLETED")
print("=" * 55)
