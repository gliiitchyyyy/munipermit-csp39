import csv
import sys
filename = sys.argv[1]
with open(filename, newline="") as handle:
    rows = list(csv.DictReader(handle))
total = next((r for r in rows if r.get("Name") == "Aggregated"), None)
assert total, "No aggregated Locust results available"
p95 = float(total["95%"])
count = int(total["Request Count"])
failures = int(total["Failure Count"])
print(f"Locust 200 virtual users: {count} requests, p95={p95:.1f} ms, failures={failures}")
assert count > 200, "Insufficient load-test traffic"
assert failures == 0, f"Load-test requests failed: {failures}"
assert p95 < 2000, f"NFR-01 p95 requirement not achieved: {p95} ms"
