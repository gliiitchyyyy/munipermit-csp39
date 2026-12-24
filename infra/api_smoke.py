"""Black-box HTTP smoke test against Docker Compose application.

Fictional demo accounts and synthetic documents only. Do not run against production.
"""
import io
import os
import requests

BASE = os.environ.get("MUNIPERMIT_URL", "http://127.0.0.1:8000/api")
PASS = "DemoPass!2026"
session = requests.Session()
session.timeout = 10


def call(method, path, token=None, expected=200, **kwargs):
    response = session.request(method, BASE + path,
        headers={"Authorization": "Token " + token} if token else {},
        timeout=15, **kwargs)
    assert response.status_code == expected, (
        method, path, expected, response.status_code, response.text[:400])
    return response.json() if "application/json" in response.headers.get("Content-Type", "") else response


def login(role):
    return call("POST", "/auth/login",
                json={"username": "demo_" + role, "password": PASS})["token"]


def main():
    applicant = login("applicant")
    clerk = login("clerk")
    director = login("director")
    reviewers = {k: login(k) for k in ("zoning", "structural", "fire")}
    documents = {
        "site_plan": ("site.pdf", io.BytesIO(b"%PDF-1.4 fictional plan"), "application/pdf"),
        "structural_drawing": ("structure.pdf", io.BytesIO(b"%PDF-1.4 fictional structure"), "application/pdf"),
        "ownership_deed": ("deed.pdf", io.BytesIO(b"%PDF-1.4 fictional deed"), "application/pdf"),
    }
    case = call("POST", "/applications", applicant, expected=201,
                files=documents,
                data={"address": "Synthetic plot A101", "zone": "B", "floors": "3", "area": "200"})
    app_id = case["id"]
    assert float(case["fee"]) == 100.0
    call("POST", f"/applications/{app_id}/receipts", applicant, json={"reference": "DEMO-ONLY-RECEIPT"})
    call("POST", f"/applications/{app_id}/receipts/verify", clerk, json={})
    opened = call("POST", f"/applications/{app_id}/completeness", clerk, json={"complete": True})
    assert opened["reviews"] == 3

    call("POST", f"/applications/{app_id}/issue", director, expected=400, json={})
    current = call("GET", f"/applications/{app_id}", applicant)
    reviews = {r["department"]: r["id"] for r in current["reviews"]}
    assert set(reviews) == {"zoning", "structural", "fire"}
    call("POST", f"/reviews/{reviews['zoning']}/decision", reviewers["fire"], expected=403,
         json={"decision": "approved"})
    for dept, identifier in reviews.items():
        call("POST", f"/reviews/{identifier}/decision", reviewers[dept],
             json={"decision": "approved"})
    permit = call("POST", f"/applications/{app_id}/issue", director, expected=201, json={})
    assert permit["number"].startswith("BP-")
    detail = call("GET", f"/applications/{app_id}", applicant)
    permit_id = detail["permit"]["id"]
    call("POST", f"/permits/{permit_id}/extend", applicant, json={})
    call("POST", f"/permits/{permit_id}/extend", applicant, expected=400, json={})
    visible = call("GET", "/public/permits")
    assert any(x["number"] == permit["number"] for x in visible)
    assert "applicant_name" not in str(visible) and "ownership_deed" not in str(visible)
    call("POST", "/auth/logout", applicant, json={})
    call("GET", "/auth/me", applicant, expected=401)
    print("PASS - End-to-end Docker HTTP: submission, receipt, completeness, 3 reviews, issue guard, permit, privacy, extension, token logout.")


if __name__ == "__main__":
    main()
