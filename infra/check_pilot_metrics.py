"""Validate synthetic pilot analytics after --count 500 seeding."""
import requests

base = "http://127.0.0.1:8000/api"
session = requests.Session()
login = session.post(base + "/auth/login",
                     json={"username": "demo_director", "password": "DemoPass!2026"},
                     timeout=10)
login.raise_for_status()
response = session.get(base + "/director/metrics",
                       headers={"Authorization": "Token " + login.json()["token"]}, timeout=15)
response.raise_for_status()
stats = response.json()
total = sum(row["count"] for row in stats["by_status"])
assert total >= 500, f"Expected at least 500 synthetic records, got {total}"
assert stats["average_review_days"] >= 0
assert 0 <= stats["decided_within_30_percent"] <= 100
print("PASS synthetic director dashboard: total cases =", total,
      "average review days =", stats["average_review_days"])
